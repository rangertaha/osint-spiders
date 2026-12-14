# Docker

The image runs `scrapy` with the project settings. The default command is
`crawl articles`; pass a different command to run another spider.

By default it looks for Elasticsearch at `elasticsearch:9200` and Redis at
`redis:6379`, so run it on a Docker network with containers by those names,
or point it somewhere else with environment variables:

```bash
docker run --rm --network osint rangertaha/osint-spiders crawl feeds

docker run --rm \
  -e ELASTICSEARCH_URL=http://es.internal:9200 \
  -e REDIS_URL=redis://redis.internal:6379 \
  rangertaha/osint-spiders crawl feeds
```

`docker run --rm rangertaha/osint-spiders list` prints the spiders.

Environment variables:

* `ELASTICSEARCH_URL` (default `http://elasticsearch:9200`)
* `REDIS_URL` (default `redis://redis:6379`)
* `LOG_FILE` (empty, so logs go to stderr and show up in `docker logs`)
* `HTTPCACHE_DIR` (default `/data/httpcache`)

The container runs as an unprivileged user with `/data` as its working
directory, where Scrapy keeps the HTTP cache. Mount a volume there to keep
the cache between runs.

To build it yourself:

```bash
docker build -t osint-spiders .
```
