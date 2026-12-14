# Contributing

Bug reports and pull requests are welcome.

## Development

You need [uv](https://docs.astral.sh/uv/). Clone the repo and install the
dev and docs dependencies:

```sh
git clone https://github.com/rangertaha/osint-spiders
cd osint-spiders
uv sync --group dev --extra docs
```

Run the same checks CI runs before opening a pull request:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov
uv run pip-audit --skip-editable
uv run sphinx-build -W --keep-going -b html docs docs/_build/html
```

The tests are offline. They don't contact live sites, Elasticsearch, Redis or
RabbitMQ, and new tests should keep it that way.

If you add or change a spider, keep the defaults polite: obey robots.txt,
keep the download delay and per-domain limits, and don't add code that gets
around logins, paywalls or rate limits.

## Pull requests

Keep a pull request to one change, add a test for any bug it fixes, and add a
line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
