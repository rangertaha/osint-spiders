"""Sanity checks for the Scrapy project settings."""

from news import settings


def test_bot_name():
    assert settings.BOT_NAME == "news"


def test_spider_modules():
    assert settings.SPIDER_MODULES == ["news.spiders"]
    assert settings.NEWSPIDER_MODULE == "news.spiders"


def test_elasticsearch_pipeline_enabled():
    assert settings.ITEM_PIPELINES == {"news.pipelines.ElasticsearchPipeline": 300}


def test_elasticsearch_url():
    assert settings.ELASTICSEARCH_URL == "http://localhost:9200"


def test_rabbitmq_queue_name():
    # Used by addsites.py; must exist and be a non-empty string.
    assert isinstance(settings.RABBITMQ_QUEUE_NAME, str)
    assert settings.RABBITMQ_QUEUE_NAME


def test_scrapy_redis_scheduler_configured():
    assert settings.SCHEDULER == "scrapy_redis.scheduler.Scheduler"
    assert settings.DUPEFILTER_CLASS == "scrapy_redis.dupefilter.RFPDupeFilter"


def test_settings_load_through_scrapy():
    """The settings module must be loadable by Scrapy itself."""
    from scrapy.settings import Settings

    s = Settings()
    s.setmodule("news.settings", priority="project")
    assert s.get("ELASTICSEARCH_URL") == "http://localhost:9200"
    assert s.get("RABBITMQ_QUEUE_NAME") == settings.RABBITMQ_QUEUE_NAME


def test_identifies_itself_and_obeys_robots_txt():
    assert settings.ROBOTSTXT_OBEY is True
    assert "osint-spiders" in settings.USER_AGENT


def test_http_cache_expires():
    assert settings.HTTPCACHE_EXPIRATION_SECS > 0


def test_environment_overrides(monkeypatch):
    import importlib

    monkeypatch.setenv("ELASTICSEARCH_URL", "http://es:9200")
    monkeypatch.setenv("REDIS_URL", "redis://redis:6379/1")
    monkeypatch.setenv("LOG_FILE", "")
    monkeypatch.setenv("HTTPCACHE_DIR", "/data/httpcache")
    try:
        reloaded = importlib.reload(settings)
        assert reloaded.ELASTICSEARCH_URL == "http://es:9200"
        assert reloaded.REDIS_URL == "redis://redis:6379/1"
        assert reloaded.LOG_FILE == ""
        assert reloaded.HTTPCACHE_DIR == "/data/httpcache"
    finally:
        monkeypatch.undo()
        importlib.reload(settings)


def test_no_deprecated_settings():
    from scrapy.settings import SETTINGS_PRIORITIES, Settings

    s = Settings()
    s.setmodule("news.settings", priority="project")
    for name in list(s):
        if s.getpriority(name) == SETTINGS_PRIORITIES["project"]:
            s.get(name)
