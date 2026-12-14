# osint-spiders

osint-spiders is a set of [Scrapy](https://scrapy.org/) spiders for open
source intelligence research on news coverage. They find RSS/Atom feeds on
news sites and pull full articles, then index everything into Elasticsearch
so analysts and researchers can search and track what's being reported.

It's meant for defensive and research work: threat intelligence, media
monitoring, disinformation research and journalism. Read
[Responsible use](responsible-use.md) before running a crawl.

```bash
pip install osint-spiders
```

```{toctree}
:maxdepth: 2

usage
spiders
configuration
docker
responsible-use
api
changelog
```
