# WorkWorth architecture and design

## Approved direction

WorkWorth is a responsive, English-first set of six freelance pricing tools. Calculations are client-side and deterministic. The quote generator does not upload client data or persist it by default. No database, accounts, AI API, paid service, or third-party analytics is needed.

## Architecture

Use a static-first multi-page site in plain HTML, CSS, and JavaScript. This is simpler and more reliable than introducing a framework for six deterministic browser calculators, provides content-bearing HTML for crawlers, and has no runtime dependencies. Each public route gets its own `index.html` and page-specific copy/metadata. Shared CSS and calculator logic live under `public/assets/`. There is no server-side app, client-data API, or installation-time package dependency.

The local preview uses the platform-managed Python static server. The production-ready build is the static `public/` directory. Any publishing or external hosting remains a separate, conditional step; do not publish publicly unless the approved project flow explicitly allows it and zero-cost/access conditions are met.

### Planned structure

- `public/index.html`
- `public/<route>/index.html` for each tool and information page
- `public/assets/css/site.css`
- `public/assets/js/site.js`
- `public/assets/js/calculators.js`
- `public/manus-routes.json`
- `public/robots.txt`
- `tools/generate_sitemap.py` — creates a sitemap only when given a verified public origin
- `README.md`
- `requirements.md`
- `architecture.md`
- `docs/WORKWORTH_HERMES_AGENT_PROMPT.md`
- `docs/WORKWORTH_BLUEPRINT.md`
- `docs/WORKWORTH_AUDIT.md`

## Design direction

**Movement:** editorial financial utility; precise like a well-made invoice, with the warmth of a freelancer's field notebook. The approved WorkWorth name provides the wordmark; do not create fictional customer proof or unsupported trust badges.

**Principles:** show the calculation, keep the interface calm, distinguish assumptions from results, and protect user-entered data.

**Palette:** deep teal `#0F766E` is the primary brand hue for the money/productivity domain. Use ink `#0F172A`, muted slate `#475569`, warm white `#F8FAFC`, white panels, and muted teal/amber only as supporting signals. No purple/indigo or default blue-cyan gradient. Verify text and controls meet the required contrast ratios.

**Typography:** Bricolage Grotesque for display headings and IBM Plex Sans for body/UI; use no more than three weights. Body type is at least 16px, line-height approximately 1.5, and prose measure near 65 characters. Load local/system fallbacks so the page remains legible if remote font delivery is unavailable.

**Layout:** generous, left-aligned editorial pages with varied section widths. Do not repeat identical three-card feature grids. Tool pages use a split workspace: a labeled input column and a persistent, clearly separated result/breakdown column on wide screens, reordered as a single column on narrow screens. The home page uses a text-led hero and an asymmetric directory of tools with varied row/card treatments, not a repetitive card grid.

**Signature motifs:** small calculation-step markers; ruled numeric breakdowns; a custom wordmark treatment based on the exact WorkWorth name. Use functional SVG line icons only where they improve scanning. Skip decorative hero photography and generic stock imagery if no collected asset strengthens the product.

**Interaction:** visible form labels, concise helper text, inline validation, immediate deterministic results after meaningful input, clear copy/print actions, keyboard operation, visible focus, and reduced-motion support. Use simple color/shadow feedback rather than scale transforms. Motion should be sparse and static under `prefers-reduced-motion`.

**Brand essence:** a transparent pricing desk for independent professionals. Personality: candid, capable, composed.

**Voice:** say what the tool calculates and what it assumes. Example lines: “Build a rate from the income you want to keep.” “Every number in this estimate is yours to change.”

## Routes and rendering

Each route is a real directory-backed HTML document so content and metadata appear in the initial response without JavaScript. Pages are `/`, `/hourly-rate-calculator/`, `/freelance-project-pricing-calculator/`, `/freelance-income-calculator/`, `/upwork-fee-calculator/`, `/freelance-quote-generator/`, `/monthly-retainer-calculator/`, `/about/`, and `/privacy/`. Include `/contact/` only if real contact information already exists in authorized source materials.

Do not emit a canonical URL or absolute `og:url` until a real public origin is configured. Supply route-specific title, description, Open Graph text, and Twitter-card metadata. For the share image, use a project-local branded SVG only if supported, or omit the image until a durable public asset URL exists. Include valid structured data only where page content truly qualifies.

`public/manus-routes.json` lists every authored route for Manus navigation. `robots.txt` allows public routes but does not guess a sitemap URL. Since a valid sitemap requires absolute public URLs, the included generator accepts only a verified production origin and outputs `public/sitemap.xml`; leave it ungenerated until a real origin is known. Keep staging/private routes out of the public sitemap.

## Calculation contracts

Keep pure calculation functions in `calculators.js` and test them directly using Node's built-in test runner when possible. Follow the formulas in the approved prompt and blueprint, including explicit operating-loss display and the stated order of adjustments. Format currencies without implying exchange-rate conversion.

## Accessibility, privacy, and quality

Use semantic landmarks, one H1 per page, associated labels, keyboard-accessible controls, 44px minimum touch targets, visible focus, `aria-invalid`/`aria-describedby` for errors, and status announcements for updated results. No control depends on hover. No client-side text is injected as HTML. Quote details remain in the current page session and are not sent to a server or written to local storage by default. Test narrow and desktop layouts, formula boundaries, route links, metadata, and static 404 behavior.
