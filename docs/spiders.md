# Spiders

| Spider | Class | What it does |
| --- | --- | --- |
| `articles` | {class}`news.spiders.articles.ArticleSpider` | Crawls the domains in `news/data/news.txt` and extracts articles with [newspaper4k](https://github.com/AndyTheFactory/newspaper4k): title, summary, authors, keywords, publish date and top image. Only articles longer than 1500 characters are kept. |
| `feeds` | {class}`news.spiders.feed_item.FeedItemSpider` | Fetches each domain in `news/data/feeds.txt`, follows the RSS/Atom autodiscovery links on the page, and yields a `FeedUrl` for every response that feedparser reads as a feed. |
| `urls` | {class}`news.spiders.feed_urls.FeedUrlSpider` | Crawls the domains in `news/data/news.txt` following feed-looking links (`*.xml`, `*.rss`, `*feed*`, ...) and yields a `FeedUrl` for responses served as RSS, Atom, RDF or XML. |
| `sites` | {class}`news.spiders.news_sites.NewsSiteSpider` | Crawls feed index pages (the New York Times RSS index) and yields a `FeedUrl` for each feed link. |

## Seed lists

The seed lists are plain text files with one domain per line, shipped in
the package under `news/data/` and loaded with
{func}`news.seeds.load_seed_lines`:

| File | Used by | Contents |
| --- | --- | --- |
| `news.txt` | `articles`, `urls` | News site domains |
| `feeds.txt` | `feeds` | Domains to check for feeds |
| `sites.txt` | `sites` | Allowed domains |
| `terms.txt` | none | Security and OSINT keywords, kept for reference |

## Items

Every item is indexed into the `news` Elasticsearch index by
{class}`news.pipelines.ElasticsearchPipeline`. The document id is the MD5 of
the item URL, so crawling the same page again updates the document instead
of adding a new one, and `timestamp` is set to the time it was indexed (UTC).
