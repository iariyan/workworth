# Launching WorkWorth on a real domain

The default build is deliberately `noindex` with no canonical or sitemap,
because guessing a production origin would poison indexing. When a real
domain exists, one command flips everything on:

```bash
python3 tools/build_site.py --site-url https://your-domain.example
```

That emits canonical URLs, Open Graph URLs, `sitemap.xml` (with lastmod
and priorities) and indexable robots meta. Structured data
(WebApplication, FAQPage, BreadcrumbList, Article) is always present.

For Google AdSense, once approved:

```bash
python3 tools/build_site.py --site-url https://your-domain.example \
  --adsense-id ca-pub-1234567890123456
```

That additionally emits `ads.txt`, the AdSense loader, and labelled,
height-reserved ad slots (home, below each calculator, mid-guide) so ads
never shift the layout. Nothing loads from Google before that flag is
supplied. Privacy, terms and cookie pages already describe this honestly.

Deploy `public/` to any static host. `_headers` and `_redirects` are
included for Cloudflare Pages / Netlify-style hosts.
