# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.0] - 2026-12-13

### Changed

- The spiders now obey robots.txt (`ROBOTSTXT_OBEY = True`) and send an
  `osint-spiders/<version>` user agent with the project URL. Set
  `ROBOTSTXT_OBEY` or `USER_AGENT` to change that.
- `ElasticsearchPipeline.process_item()` no longer takes a `spider`
  argument, which Scrapy 2.20 deprecates.
- HTTP cache entries expire after an hour instead of never, so repeat
  crawls pick up new articles.
- Removed `CONCURRENT_REQUESTS_PER_IP`, deprecated in Scrapy;
  `CONCURRENT_REQUESTS_PER_DOMAIN` still limits each site to 5.
- `ELASTICSEARCH_URL`, `REDIS_URL`, `LOG_FILE` and `HTTPCACHE_DIR` are read
  from the environment when set.
- Updated to Scrapy 2.20, elasticsearch 9.6, newspaper4k 0.9.6.1 and
  pika 1.5. The lxml override and `lxml_html_clean` dependency are gone,
  so plain pip installs work on Python 3.14.
- Built with hatchling; the version lives in `news/__init__.py`.

### Added

- Dockerfile and a workflow that pushes a multi-arch image to Docker Hub on
  version tags.
- Sphinx docs on GitHub Pages, with a responsible use page.
- CI checks for pip-audit, the docs build and the Docker image, and an 80%
  coverage threshold. CodeQL and Dependabot.
- SECURITY.md, CONTRIBUTING.md, issue and pull request templates.

### Fixed

- The `feeds` spider failed on every start URL because `feeds.txt` lists
  bare domains without a scheme. It now fetches them over http and follows
  RSS/Atom autodiscovery links.
- The `feeds` spider reported sitemaps and well-formed HTML pages as feeds.
  A response now needs a feed version from feedparser.
- The `urls` spider reported XHTML pages as feeds because its Content-Type
  check matched any type containing "xml".
- Timestamps were stored as naive local time, which Elasticsearch reads as
  UTC. They're now UTC.

## [0.2.0] - 2026-12-13
### Added

- `ELASTICSEARCH_URL` setting, consumed by `ElasticsearchPipeline` via
  `from_crawler` (elasticsearch-py 8+ removed the implicit localhost default).
- `RABBITMQ_QUEUE_NAME` setting (default `news_urls`), which `addsites.py`
  has always referenced.
- Offline pytest suite (`tests/`) covering spider parse methods, the
  Elasticsearch pipeline (mocked client), item definitions, settings, and a
  `scrapy list` smoke test.
- GitHub Actions CI workflow (`.github/workflows/ci.yml`): pytest, Ruff, and
  mypy on Python 3.12, 3.13, and 3.14.
- GitHub Actions publish workflow (`.github/workflows/publish.yml`) building
  and publishing to PyPI via Trusted Publishing on release.
- mypy configuration (with overrides for untyped dependencies) and pytest /
  coverage configuration in `pyproject.toml`.
- This changelog.

### Changed

- Seed data files moved from `news/*.txt` to `news/data/*.txt` and declared
  as setuptools package data, so they ship in the wheel and sdist.
- Require Python >= 3.12.
- Scrapy upgraded to the 2.17 line.
- elasticsearch client upgraded to 9.x.
- `lxml >= 6` forced via a `[tool.uv]` `override-dependencies` entry so the
  project installs on Python 3.14 (temporary until newspaper4k lifts its
  `lxml < 6` cap; `lxml_html_clean` covers the `lxml.html.clean` split).
- Renamed the duplicate spider class names: `feed_urls.NewsFeedSpider` is now
  `FeedUrlSpider` and `news_sites.NewsFeedSpider` is now `NewsSiteSpider`
  (spider names `urls` and `sites` are unchanged).
- Rewrote the README with installation, usage, configuration, and deployment
  documentation.
- `requirements.txt` kept in sync with `pyproject.toml` dependencies.

### Fixed

- Spider seed lists were `open()`ed at import time with paths relative to the
  current working directory, so the spiders only worked when run from the
  repository root and broke entirely when installed from a wheel (the `.txt`
  files were not packaged). Spiders now load their seeds in `__init__` via
  `news.seeds.load_seed_lines()`, which resolves the files through
  `importlib.resources`, and the files are packaged under `news/data/`.
- `addsites.py` crashed with `AttributeError` because
  `news.settings.RABBITMQ_QUEUE_NAME` did not exist; the setting is now
  defined.
- The `urls` spider (`FeedUrlSpider.parse_item`) yielded duplicate items when
  a response's Content-Type matched more than one entry in `content_types`
  (e.g. `application/xml` matched both `application/xml` and `xml`); it now
  yields at most one item per response.

## [0.1.0] - 2026-06-06

First packaged version.

### Added

- `pyproject.toml` (PEP 621) packaging as the `osint-spiders` distribution,
  version 0.1.0, replacing the empty `setup.py`.
- Ruff configuration.

### Changed

- Cleaned up and modernized the spiders, pipeline, settings, `addsites.py`,
  and `requirements.txt`.

## Initial development (2016-06-15 - 2016-08-14)

The project was originally developed in 2016 without tagged releases; the
notes below are reconstructed from the git history.

- 2016-06-15/16 - repository created; initial Scrapy project (`news`) with a
  feeds spider, Elasticsearch pipeline, items, and settings.
- 2016-06-17 - package restructured to a top-level `news/` package;
  `addsites.py` (RabbitMQ publisher) added.
- 2016-07-29/30 - `feed_urls` spider added; Django-style management commands
  removed; `articles` and `feed_item` spiders added along with seed data
  files (`news.txt`, `feeds.txt`, `terms.txt`); settings and pipeline
  reworked (scrapy-redis scheduler and dupefilter, autothrottle, HTTP cache).
- 2016-08-03 - `news_sites` spider added; sample NYTimes feed list captured.
- 2016-08-13/14 - item, settings, and `feed_urls` spider refinements.

[Unreleased]: https://github.com/rangertaha/osint-spiders/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/rangertaha/osint-spiders/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/rangertaha/osint-spiders/releases/tag/v0.2.0
[0.1.0]: https://github.com/Rangertaha/osint-spiders/commit/5775512
