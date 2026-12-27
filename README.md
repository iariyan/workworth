# WorkWorth

**Know your worth. Price your work.**

Free calculators for freelancers — hourly rates, project pricing, platform
fees, quotes, invoices, retainers, billable hours, tax set-aside and more.
Everything runs in the browser: no account, no upload, no tracking. Numbers
you save stay in your own browser's local storage.

## Tools

| Tool | What it does |
| --- | --- |
| [Hourly rate calculator](public/hourly-rate-calculator) | Rate from take-home goal, expenses, benefits, tax reserve, margin and billable capacity |
| [Project pricing calculator](public/freelance-project-pricing-calculator) | Labor, revisions, contingency, rush, discount, tax, deposit split |
| [Income & take-home calculator](public/freelance-income-calculator) | Revenue after fees, expenses and estimated tax — losses shown honestly |
| [Upwork fee calculator](public/upwork-fee-calculator) | Fee from the exact rate on your contract, plus gross-up |
| [Platform fee comparison](public/platform-fee-calculator) | Fiverr vs Stripe vs PayPal vs Upwork vs direct, editable rates |
| [Quote generator](public/freelance-quote-generator) | Itemised printable quote with expiry date |
| [Invoice generator](public/freelance-invoice-generator) | Invoice with tax, discount, amount paid and balance due |
| [Retainer calculator](public/monthly-retainer-calculator) | Included hours, commitment discount, reserved capacity, overage |
| [Billable hours calculator](public/billable-hours-calculator) | Time entries, rounding increments, effective rate |
| [Day rate calculator](public/day-rate-calculator) | Hourly ↔ day/week/month/year with utilization |
| [Rate raise calculator](public/rate-raise-calculator) | Value of an increase, plus a client email script |
| [Tax set-aside calculator](public/tax-set-aside-calculator) | How much of each payment to move aside |
| [Late fee calculator](public/late-fee-calculator) | Accrued late fee, plus a reminder script |

Six [guides](public/guides) explain the reasoning behind the numbers.

Handy details: share links carry your inputs in the URL, scenarios can be
saved on-device and compared, results export to CSV, a quote turns into an
invoice with one click, and your calculated rate prefills the other tools.
Add `?embed=1` to any tool URL for a chrome-free embeddable version. The
site works offline after the first visit (service worker) and has a dark
theme.

## Run it locally

Requirements: Python 3 and Node.js 18+. No dependencies to install.

```bash
python3 tools/build_site.py
python3 -m http.server 3000 --directory public
# open http://localhost:3000/
```

## Tests and checks

```bash
node --test tests/calculators.test.mjs   # calculator math (22 tests)
python3 tools/check_site.py              # links, metadata, schema, labels
```

CI runs both, plus a check that the committed `public/` output matches a
fresh build.

## How it's put together

- `tools/build_site.py` — static generator (no dependencies)
- `tools/site_data.py` — tool copy, titles, FAQs, related links
- `tools/guides.py` — guide articles
- `public/assets/js/calculators.mjs` — pure, tested calculation functions
- `public/assets/js/app.mjs` — forms, documents, save/share/export
- `public/assets/css/site.css` — the whole design system, light and dark

## Launching: SEO and ads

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

## Fee data

Presets are taken from official pricing pages and dated on the page:
Upwork's freelancer service fee is variable (0–15% per contract), Fiverr
credits sellers 80%, Stripe US standard is 2.9% + $0.30, PayPal US goods
& services is 2.99%. All rates are editable in the UI — verify before
quoting, and open a "fee rate changed" issue if a preset goes stale.

## Privacy

Calculations are local JavaScript. Quote and invoice details are not sent
anywhere and are saved only if you press Save (browser local storage).
Share links encode inputs in the URL, so treat them like the numbers they
contain. See the site's privacy page for the full picture.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The short version: no invented
numbers, everything in the browser, show the working, accessible by
default.
