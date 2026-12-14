from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule

from news.items import FeedUrl
from news.seeds import load_seed_lines


class FeedUrlSpider(CrawlSpider):
    """Crawls news sites for links served as RSS, Atom or XML feeds."""

    name = "urls"
    content_types = (
        "application/rss+xml",
        "application/atom+xml",
        "application/rdf+xml",
        "application/xml",
        "text/xml",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        domains = load_seed_lines("news.txt")
        self.allowed_domains = domains
        urls = [f"http://{domain}" for domain in domains if "www" in domain]
        urls.extend(f"http://www.{domain}" for domain in domains if "www" not in domain)
        self.start_urls = urls

    rules = (
        Rule(
            LinkExtractor(
                allow=(
                    r".*\.xml$",
                    r".*\.atom$",
                    r".*\.rss$",
                    r".*\.feed$",
                    r".*\.feeds$",
                ),
            ),
            callback="parse_item",
        ),
        Rule(
            LinkExtractor(
                allow=(r".*xml.*", r".*rss.*", r".*feed.*", r".*feeds.*"),
            ),
            callback="parse_item",
            follow=True,
        ),
        Rule(LinkExtractor(allow=(r".*",))),
    )

    def parse_item(self, response):
        header = response.headers.get("Content-Type", b"").decode("latin-1")
        media_type = header.split(";")[0].strip().lower()
        if media_type in self.content_types:
            self.logger.info(response.url)
            yield FeedUrl(url=response.url)
