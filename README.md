# WorkWorth

Know Your Worth. Price Your Work.

WorkWorth is an English-first toolkit for freelancer rates, project estimates, fee assumptions, take-home planning, printable quotes, and retainers. Its calculations run in the browser. It has no accounts, database, AI API, quote submission endpoint, or package dependencies.

## Pages

- `/` — overview and tool directory
- `/hourly-rate-calculator/`
- `/freelance-project-pricing-calculator/`
- `/freelance-income-calculator/`
- `/upwork-fee-calculator/`
- `/freelance-quote-generator/`
- `/monthly-retainer-calculator/`
- `/about/`
- `/privacy/`
- `/contact/` — explains that no monitored support channel is configured yet

The contact page does not invent an email address or include a nonfunctional message form. The generator also emits `public/404.html` for static hosts that support a custom not-found document.

## Run locally

Requirements: Python 3 and Node.js 18 or newer. No dependency installation is needed.

```bash
python3 tools/build_site.py
python3 -m http.server 3000 --bind 0.0.0.0 --directory public
```

Open `http://localhost:3000/`. The Manus WebDev preview uses a platform-managed Python static server; do not start a second resident server in a shell.

## Tests

Run the deterministic calculator tests with Node's built-in test runner:

```bash
node --test tests/calculators.test.mjs
```

Regenerate static HTML after editing route copy or metadata:

```bash
python3 tools/build_site.py
```

## SEO and public launch

Preview pages are generated with `noindex,nofollow` and no canonical or sitemap because a real public origin is not configured. Do not replace that with the preview URL. Once an authorized, real production origin exists, regenerate the site with that origin:

```bash
python3 tools/build_site.py --site-url https://your-verified-public-origin.example
```

The command accepts an HTTPS origin only and creates accurate canonical URLs, indexable metadata, `robots.txt` with sitemap location, and a sitemap of the actual routes. The example origin above is illustrative; do not use it as a real setting. No public host, custom domain, or paid plan is authorized by this repository.

The Upwork fee range is sourced from Upwork's official help page. WorkWorth displays the 0%–15% per-contract range and requires the user to enter the exact rate shown for their contract. Source checked 2026-12-23: <https://support.upwork.com/hc/en-us/articles/211062538-Learn-about-the-Freelancer-Service-Fee>.

## Privacy

Calculations are local JavaScript. Quote details are not posted to a WorkWorth server and are not saved automatically. The Manus preview platform may process technical logs or service metrics. WorkWorth's injected site analytics are disabled; platform/CDN telemetry may remain. Read `/privacy/` for the app-facing summary.

## Delivery limits

No GitHub repository or Railway deployment is configured by this local project. Those steps require already-authorized access and verified zero-cost availability. Never enable billing, add payment information, expose the repository, connect a custom domain, or switch providers without the required authorization.
