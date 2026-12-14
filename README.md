# osint-spiders

[![CI](https://github.com/rangertaha/osint-spiders/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/osint-spiders/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/osint-spiders/coverage.json)](https://github.com/rangertaha/osint-spiders/actions/workflows/pages.yml)
[![PyPI](https://img.shields.io/pypi/v/osint-spiders)](https://pypi.org/project/osint-spiders/)
[![Python](https://img.shields.io/pypi/pyversions/osint-spiders)](https://pypi.org/project/osint-spiders/)
[![Docs](https://img.shields.io/badge/docs-github%20pages-blue)](https://rangertaha.github.io/osint-spiders/)
[![Docker](https://img.shields.io/docker/v/rangertaha/osint-spiders?sort=semver&label=docker)](https://hub.docker.com/r/rangertaha/osint-spiders)
[![License](https://img.shields.io/github/license/rangertaha/osint-spiders)](LICENSE)

OSINT [Scrapy](https://scrapy.org/) spiders for researching news coverage.

They find RSS/Atom feeds on news sites and pull full articles with
[newspaper4k](https://github.com/AndyTheFactory/newspaper4k), then index
everything into Elasticsearch so you can search and track what's being
reported. It's meant for defensive and research work: threat intelligence,
media monitoring, disinformation research and journalism.

* Feed discovery from site links and RSS/Atom autodiscovery tags
* Article title, summary, authors, keywords, publish date and top image
* Distributed crawling and pause/resume through Redis
* Polite defaults: obeys robots.txt, identifies itself, throttles per site

## Responsible use

Only collect what you have a right to collect. Follow the law and each
site's terms of service, keep the robots.txt and throttling defaults, set
`USER_AGENT` so site owners can reach you, and don't use the spiders to get
past logins, paywalls or rate limits, or to collect data on private
individuals. See [Responsible use](https://rangertaha.github.io/osint-spiders/responsible-use.html)
in the docs.

## Requirements

* Python 3.12+
* [Redis](https://redis.io/) for the scrapy-redis scheduler
* [Elasticsearch](https://www.elastic.co/elasticsearch) 9 for the scraped items

## Installation

```bash
pip install osint-spiders
```

Or from a checkout with [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/rangertaha/osint-spiders
cd osint-spiders
uv sync
```

## Usage

Inside the repo `scrapy.cfg` points Scrapy at the settings:

```bash
uv run scrapy list
uv run scrapy crawl articles
```

When installed from PyPI, set the settings module yourself:

```bash
export SCRAPY_SETTINGS_MODULE=news.settings
scrapy list
scrapy crawl feeds
```

| Spider     | What it does |
| ---------- | ------------ |
| `articles` | Crawls the news sites in `news/data/news.txt` and yields full articles |
| `feeds`    | Checks the domains in `news/data/feeds.txt` for RSS/Atom feeds |
| `urls`     | Crawls the news sites for links served as RSS, Atom or XML |
| `sites`    | Collects feed links from feed index pages |

## Configuration

Elasticsearch and Redis default to localhost. Set them, the log file and the
HTTP cache directory with environment variables:

```bash
export ELASTICSEARCH_URL=http://es.internal:9200
export REDIS_URL=redis://redis.internal:6379/0
export LOG_FILE=          # empty logs to stderr
export HTTPCACHE_DIR=$HOME/.cache/osint-spiders
scrapy crawl articles
```

Any other setting can be changed per run with `-s`, for example
`scrapy crawl articles -s DEPTH_LIMIT=2`. The full list is in the
[docs](https://rangertaha.github.io/osint-spiders/configuration.html).

## Docker

Images are on [Docker Hub](https://hub.docker.com/r/rangertaha/osint-spiders)
from 0.3.0. The image runs `scrapy` and defaults to `crawl articles`:

```bash
docker run --rm \
  -e ELASTICSEARCH_URL=http://es.internal:9200 \
  -e REDIS_URL=redis://redis.internal:6379 \
  rangertaha/osint-spiders crawl feeds
```

Without those variables it expects containers named `elasticsearch` and
`redis` on the same Docker network.

## Development

```bash
uv sync --group dev --extra docs
uv run ruff check . && uv run ruff format --check .
uv run mypy
uv run pytest --cov
```

The tests don't contact live sites, Elasticsearch, Redis or RabbitMQ. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
