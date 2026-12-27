# Changelog

## 2.0.0 — 2026-12-27

A ground-up upgrade of the original six-tool MVP.

### Added
- Seven new tools: platform fee comparison (Fiverr/Stripe/PayPal/Upwork/
  direct), invoice generator, billable hours calculator, day rate
  calculator, rate raise calculator with email script, tax set-aside
  calculator, late fee calculator with reminder script.
- Six SEO guides with worked examples, FAQs and internal links to tools.
- Tool directory with search and category filters (`/tools/`).
- Shareable URLs (inputs encoded in the link), saved scenarios in local
  storage, CSV export, copy-ready breakdowns.
- Workflow chaining: calculated rate prefills other tools; a quote turns
  into an invoice carrying its line items.
- Dark theme with system-preference detection and persistence.
- PWA manifest and offline service worker; `?embed=1` chrome-free mode.
- Structured data (WebApplication, FAQPage, BreadcrumbList, Article,
  WebSite, Organization), Open Graph image, Twitter large cards.
- Terms, cookies and rewritten privacy/about/contact pages with a real
  contact channel (GitHub issues).
- AdSense readiness: `--adsense-id` build flag emits ads.txt, loader and
  labelled height-reserved slots. Nothing loads from Google by default.
- CI (tests, build freshness, site checks), issue templates, security and
  contributing docs.

### Changed
- Hourly rate calculator: benefits, profit margin, day-rate equivalent and
  a billable-time sensitivity row.
- Project pricing: discount, tax/VAT, deposit split, effective rate.
- Quote generator: document number, discount, tax, subtotal rows; empty
  optional fields no longer print as dashes.
- Retainer: overage hours/rate and annual contract value.
- Upwork fee: gross-up ("what to charge to keep X").
- 28 currencies with locale-aware formatting (yen has no minor unit;
  rupee uses Indian grouping).
- Design: warm-paper ledger identity, Fraunces + IBM Plex Sans, varied
  layouts, styled FAQs, 16px inputs, contrast fixes throughout.

### Fixed
- FAQ sections were completely unstyled.
- Stale results could remain on screen after inputs became invalid.
- `--site-url` accepted localhost/example origins; now refused.
- Example dates are generated relative to today instead of hard-coded.
- Removed all preview-platform references and the public routes file.

## 1.0.0 — 2026-12-23

Initial MVP: six calculators (hourly rate, project pricing, income,
Upwork fee, quote generator, retainer), about/privacy/contact pages,
noindex preview build.
