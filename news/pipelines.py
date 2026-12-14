import hashlib
from datetime import UTC, datetime

from elasticsearch import Elasticsearch


class ElasticsearchPipeline:
    """Indexes every item into the ``news`` index, keyed by the MD5 of its URL."""

    def __init__(self, url="http://localhost:9200"):
        self.es = Elasticsearch(url)

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            url=crawler.settings.get("ELASTICSEARCH_URL", "http://localhost:9200")
        )

    def get_id(self, item):
        url = item.get("url")
        if url:
            return hashlib.md5(url.encode("utf-8"), usedforsecurity=False).hexdigest()
        return None

    def process_item(self, item):
        item["timestamp"] = datetime.now(UTC)
        self.es.index(index="news", id=self.get_id(item), document=dict(item))
        return item
