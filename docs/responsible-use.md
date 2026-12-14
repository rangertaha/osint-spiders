# Responsible use

osint-spiders collects public news articles and feeds for research. It's
built for defensive and research work such as threat intelligence, media
monitoring, disinformation research and journalism. It isn't meant for
collecting data on private individuals, getting around access controls, or
loading sites with traffic.

If you run it:

* Follow the law where you are and where the sites are, including copyright
  and data protection law (GDPR, CCPA and similar) for anything you store.
* Respect each site's terms of service. Some news sites don't allow
  automated collection or reuse of their content.
* Keep the polite defaults: `ROBOTSTXT_OBEY = True`, the download delay,
  AutoThrottle and the per-domain limits. Don't raise concurrency against a
  single site.
* Set `USER_AGENT` to identify yourself with a way to contact you.
* Don't use it to get past logins, paywalls, CAPTCHAs or rate limits.
* Keep what you collect secure, store only what your research needs, and
  delete it when you're done.

The project is provided as is under the MIT license. You're responsible for
how you use it.
