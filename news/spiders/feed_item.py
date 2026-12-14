import feedparser
from scrapy.http import Response, TextResponse
from scrapy.spiders import Spider

from news.items import FeedUrl
from news.seeds import load_seed_lines

FEED_LINK_TYPES = ("application/rss+xml", "application/atom+xml", "application/rdf+xml")


class FeedItemSpider(Spider):
    """Checks the seed domains for RSS/Atom feeds and yields the feed URLs."""

    name = "feeds"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # feeds.txt lists bare domains, which Scrapy rejects without a scheme.
        self.start_urls = [
            line if "://" in line else f"http://{line}"
            for line in load_seed_lines("feeds.txt")
        ]

    def parse(self, response: Response):
        page = feedparser.parse(response.body)
        # A sitemap or well-formed HTML page also parses without errors, but
        # only a real feed gets a version.
        if page.version and not page.bozo:
            self.logger.info(response.url)
            yield FeedUrl(url=response.url)
            return

        if not isinstance(response, TextResponse):
            return
        for link in response.css("link[rel~=alternate][href]"):
            link_type = (link.attrib.get("type") or "").split(";")[0].strip().lower()
            if link_type in FEED_LINK_TYPES:
                yield response.follow(link.attrib["href"], callback=self.parse)
