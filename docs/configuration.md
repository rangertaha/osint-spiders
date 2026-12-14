# Configuration

Settings live in `news/settings.py`. These are the ones you're most likely
to change:

| Setting | Default | Purpose |
| --- | --- | --- |
| `ELASTICSEARCH_URL` | `http://localhost:9200` | Where `ElasticsearchPipeline` indexes items |
| `REDIS_URL` | `redis://localhost:6379` | Redis used by the scrapy-redis scheduler and duplicate filter |
| `LOG_FILE` | `news.log` | Log file; an empty value logs to stderr |
| `USER_AGENT` | `osint-spiders/<version> (+https://github.com/rangertaha/osint-spiders)` | Sent with every request |
| `ROBOTSTXT_OBEY` | `True` | Skip pages that robots.txt disallows |
| `DOWNLOAD_DELAY` | `4` | Seconds between requests to the same site, adjusted by AutoThrottle |
| `CONCURRENT_REQUESTS_PER_DOMAIN` | `5` | Parallel requests per site |
| `DEPTH_LIMIT` | `4` | How many links deep the crawl spiders go |
| `HTTPCACHE_EXPIRATION_SECS` | `3600` | How long cached responses are reused |
| `HTTPCACHE_DIR` | `httpcache` | Cache location; a relative path goes under `.scrapy/` and needs `scrapy.cfg`, so use an absolute path when installed from PyPI |
| `RABBITMQ_QUEUE_NAME` | `news_urls` | Queue used by `addsites.py` |

`ELASTICSEARCH_URL`, `REDIS_URL`, `LOG_FILE` and `HTTPCACHE_DIR` are read from environment
variables of the same name when they're set:

```bash
export ELASTICSEARCH_URL=http://es.internal:9200
export REDIS_URL=redis://redis.internal:6379/0
scrapy crawl articles
```

Anything else can be set per run with `-s NAME=value`.

If you run your own crawls, set `USER_AGENT` to something that tells site
owners who you are and how to reach you.

## addsites.py

`addsites.py` in the repository is a small helper that publishes raw HTML to
the RabbitMQ queue named by `RABBITMQ_QUEUE_NAME` (broker on `localhost`)
for URL extraction somewhere else. It isn't part of the Scrapy crawl and
isn't installed with the package.
