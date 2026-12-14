"""Offline tests for the spider parse methods using synthetic responses."""

from datetime import datetime

from scrapy.http import HtmlResponse, Request, TextResponse, XmlResponse

from news.items import Article, FeedUrl
from news.seeds import load_seed_lines
from news.spiders.articles import ArticleSpider
from news.spiders.feed_item import FeedItemSpider
from news.spiders.feed_urls import FeedUrlSpider
from news.spiders.news_sites import NewsSiteSpider

RSS_BODY = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Example News</title>
    <link>http://news.example.com/</link>
    <description>Synthetic feed for tests</description>
    <item>
      <title>First story</title>
      <link>http://news.example.com/first</link>
      <description>Story body</description>
    </item>
  </channel>
</rss>
"""


class FakeNewspaperArticle:
    """Stand-in for newspaper.Article: no network, no NLP models."""

    text = "word " * 400  # > 1500 characters

    def __init__(self, url, language="en"):
        self.url = url
        self.publish_date = datetime(2026, 1, 1)
        self.title = "Synthetic headline"
        self.summary = "Synthetic summary"
        self.top_image = "http://news.example.com/img.png"
        self.authors = ["A. Reporter"]
        self.keywords = ["news"]

    def download(self, input_html=None):
        self.html = input_html

    def parse(self):
        pass

    def nlp(self):
        pass


class TestArticleSpider:
    def make_response(self, url="http://news.example.com/world/story.html"):
        return HtmlResponse(
            url=url,
            body=b"<html><body><p>hello</p></body></html>",
            encoding="utf-8",
        )

    def test_parse_item_yields_article(self, monkeypatch):
        monkeypatch.setattr(
            "news.spiders.articles.newspaper.Article", FakeNewspaperArticle
        )
        spider = ArticleSpider()
        items = list(spider.parse_item(self.make_response()))
        assert len(items) == 1
        article = items[0]
        assert isinstance(article, Article)
        assert article["domain"] == "http://news.example.com/"
        assert article["title"] == "Synthetic headline"
        assert article["description"] == "Synthetic summary"
        assert article["url"] == "http://news.example.com/world/story.html"
        assert article["authors"] == ["A. Reporter"]
        assert article["length"] > 1500

    def test_parse_item_drops_short_articles(self, monkeypatch):
        class ShortArticle(FakeNewspaperArticle):
            text = "too short"

        monkeypatch.setattr("news.spiders.articles.newspaper.Article", ShortArticle)
        spider = ArticleSpider()
        assert list(spider.parse_item(self.make_response())) == []

    def test_parse_item_drops_untitled_articles(self, monkeypatch):
        class UntitledArticle(FakeNewspaperArticle):
            def parse(self):
                self.title = ""

        monkeypatch.setattr("news.spiders.articles.newspaper.Article", UntitledArticle)
        spider = ArticleSpider()
        assert list(spider.parse_item(self.make_response())) == []

    def test_start_urls_built_from_data_file(self):
        spider = ArticleSpider()
        assert spider.start_urls
        assert all(url.startswith("http://") for url in spider.start_urls)
        assert spider.allowed_domains


SITEMAP_BODY = b"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>http://news.example.com/first</loc></url>
</urlset>
"""


class TestFeedItemSpider:
    def test_parse_valid_feed_returns_item(self):
        response = XmlResponse(url="http://news.example.com/rss.xml", body=RSS_BODY)
        items = list(FeedItemSpider().parse(response))
        assert len(items) == 1
        assert isinstance(items[0], FeedUrl)
        assert items[0]["url"] == "http://news.example.com/rss.xml"

    def test_parse_invalid_feed_yields_nothing(self):
        response = TextResponse(
            url="http://news.example.com/broken.xml",
            body=b'<?xml version="1.0"?><rss><channel><unclosed></rss>',
            encoding="utf-8",
        )
        assert list(FeedItemSpider().parse(response)) == []

    def test_sitemap_is_not_a_feed(self):
        # Well-formed XML that isn't a feed has bozo == 0 but no version.
        response = XmlResponse(
            url="http://news.example.com/sitemap.xml", body=SITEMAP_BODY
        )
        assert list(FeedItemSpider().parse(response)) == []

    def test_plain_html_page_is_not_a_feed(self):
        response = HtmlResponse(
            url="http://news.example.com/",
            body=b"<html><head><title>Home</title></head><body></body></html>",
            encoding="utf-8",
        )
        assert list(FeedItemSpider().parse(response)) == []

    def test_follows_feed_autodiscovery_links(self):
        response = HtmlResponse(
            url="http://news.example.com/",
            body=b"""<html><head><title>Home</title>
            <link rel="alternate" type="application/rss+xml" href="/rss.xml">
            <link rel="alternate" type="application/atom+xml; charset=utf-8"
                  href="http://feeds.example.com/atom">
            <link rel="alternate" hreflang="fr" href="/fr/">
            <link rel="stylesheet" type="text/css" href="/site.css">
            </head><body></body></html>""",
            encoding="utf-8",
        )
        spider = FeedItemSpider()
        requests = list(spider.parse(response))
        assert all(isinstance(r, Request) for r in requests)
        assert [r.url for r in requests] == [
            "http://news.example.com/rss.xml",
            "http://feeds.example.com/atom",
        ]
        assert all(r.callback == spider.parse for r in requests)

    def test_binary_response_yields_nothing(self):
        from scrapy.http import Response

        response = Response(url="http://news.example.com/logo.png", body=b"\x89PNG")
        assert list(FeedItemSpider().parse(response)) == []

    def test_start_urls_have_a_scheme(self):
        # feeds.txt lists bare domains; Request() rejects URLs without a scheme.
        spider = FeedItemSpider()
        assert spider.start_urls
        for url in spider.start_urls:
            Request(url)
        assert spider.start_urls[0] == "http://10news.com"


class TestFeedUrlSpider:
    def make_response(self, content_type):
        return TextResponse(
            url="http://news.example.com/rss.xml",
            body=RSS_BODY,
            headers={"Content-Type": content_type},
        )

    def test_parse_item_yields_url_for_xml_content(self):
        spider = FeedUrlSpider()
        items = list(spider.parse_item(self.make_response("application/xml")))
        assert len(items) == 1
        assert isinstance(items[0], FeedUrl)
        assert items[0]["url"] == "http://news.example.com/rss.xml"

    def test_parse_item_ignores_html_content(self):
        spider = FeedUrlSpider()
        assert list(spider.parse_item(self.make_response("text/html"))) == []

    def test_parse_item_ignores_xhtml_content(self):
        spider = FeedUrlSpider()
        response = self.make_response("application/xhtml+xml; charset=utf-8")
        assert list(spider.parse_item(response)) == []

    def test_parse_item_accepts_feed_type_with_parameters(self):
        spider = FeedUrlSpider()
        response = self.make_response("Application/RSS+XML; charset=UTF-8")
        assert len(list(spider.parse_item(response))) == 1

    def test_parse_item_without_content_type(self):
        response = TextResponse(url="http://news.example.com/rss.xml", body=RSS_BODY)
        assert list(FeedUrlSpider().parse_item(response)) == []


class TestSeedLoading:
    """Seed lists are package data resolved via importlib.resources, so
    instantiating the spiders must work from any working directory."""

    def test_load_seed_lines_strips_and_drops_blank_lines(self):
        assert load_seed_lines("test.txt") == [
            "cnn.com",
            "foxnews.com",
            "www.nytimes.com",
        ]

    def test_spiders_load_seeds_with_unrelated_cwd(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)

        articles = ArticleSpider()
        assert articles.start_urls
        assert articles.allowed_domains

        feeds = FeedItemSpider()
        assert feeds.start_urls

        urls = FeedUrlSpider()
        assert urls.start_urls
        assert urls.allowed_domains

        sites = NewsSiteSpider()
        assert sites.allowed_domains

    def test_www_variants_added_for_bare_domains(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        spider = ArticleSpider()
        bare = [d for d in spider.allowed_domains if "www" not in d]
        assert bare, "expected at least one bare domain in news.txt"
        assert f"http://www.{bare[0]}" in spider.start_urls


class TestNewsSiteSpider:
    def test_parse_item_returns_feed_url(self):
        response = HtmlResponse(
            url="http://news.example.com/feeds/index.rss",
            body=b"<html></html>",
            encoding="utf-8",
        )
        item = NewsSiteSpider().parse_item(response)
        assert isinstance(item, FeedUrl)
        assert item["url"] == "http://news.example.com/feeds/index.rss"
