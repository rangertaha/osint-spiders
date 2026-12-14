# Usage

## Requirements

* Python 3.12+
* [Redis](https://redis.io/), used by the
  [scrapy-redis](https://github.com/rmax/scrapy-redis) scheduler and
  duplicate filter
* [Elasticsearch](https://www.elastic.co/elasticsearch) 9, where scraped
  items are indexed

Both default to `localhost`. See [Configuration](configuration.md) to point
the spiders somewhere else.

## Installation

From PyPI:

```bash
pip install osint-spiders
```

Or from a checkout with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/rangertaha/osint-spiders
cd osint-spiders
uv sync
```

## Running a crawl

Inside the repository, `scrapy.cfg` points Scrapy at the project settings:

```bash
uv run scrapy list
uv run scrapy crawl articles
```

When installed from PyPI there's no `scrapy.cfg`, so set the settings module
yourself:

```bash
export SCRAPY_SETTINGS_MODULE=news.settings
scrapy list
scrapy crawl feeds
```

Any setting can be changed for a single run with `-s`:

```bash
scrapy crawl articles -s ELASTICSEARCH_URL=http://es:9200 -s DEPTH_LIMIT=2
```

The scheduler keeps its queue in Redis between runs (`SCHEDULER_PERSIST`), so
stopping a crawl and starting it again resumes where it left off.
