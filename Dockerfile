FROM python:3.15-slim AS build
WORKDIR /src
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY news ./news
RUN uv export --frozen --no-dev --no-emit-project --no-hashes -o requirements.lock \
    && pip install --no-cache-dir --prefix=/install -r requirements.lock \
    && pip install --no-cache-dir --no-deps --prefix=/install . \
    && PYTHONPATH=$(echo /install/lib/python3.*/site-packages) \
       python -m nltk.downloader -q -d /install/share/nltk_data punkt punkt_tab

FROM python:3.15-slim
COPY --from=build /install /usr/local
RUN useradd --system --uid 10001 --home-dir /data --create-home spiders
USER spiders
WORKDIR /data
ENV SCRAPY_SETTINGS_MODULE=news.settings \
    ELASTICSEARCH_URL=http://elasticsearch:9200 \
    REDIS_URL=redis://redis:6379 \
    HTTPCACHE_DIR=/data/httpcache \
    LOG_FILE= \
    PYTHONUNBUFFERED=1
VOLUME ["/data"]
ENTRYPOINT ["scrapy"]
CMD ["crawl", "articles"]
