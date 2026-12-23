# WorkWorth requirements

## Product scope

Deliver an English-first, responsive static website for freelancers and independent professionals. Its six tools are hourly-rate planning, project pricing, income estimation, platform fees, quote generation, and monthly retainers. Supporting pages include the home page, about, and privacy; contact is conditional on a real supplied channel.

## Non-negotiable constraints

- Cost to build and operate: $0. No paid hosting/services, trials, billing activation, or payment details.
- No custom domain, DNS edits, or connection to personal domains or projects.
- No database, user account, login, AI API, unnecessary analytics, or server-side storage.
- Calculator logic is client-side, deterministic, and independently testable.
- Quote/client information stays in the browser session and is not uploaded or saved automatically.
- No fake testimonials, ratings, user counts, logos, awards, contact details, or business outcome claims.
- Platform fees appear as verified only with an official source, applicability, and check date; otherwise use manual user entry.
- GitHub/Railway actions are conditional on existing authorization and verified $0 feasibility; do not ask for credentials, bypass authentication, spend money, or wait for a check-in.

## Functional requirements

1. Hourly rate calculator exposes take-home target, annual expenses, optional estimated tax, working weeks or time off, working days, and billable hours. It displays annual billable hours, required revenue, rate, formula, and assumptions.
2. Project pricing shows base/revision labor, contingency, rush adjustment, expenses, and quote estimate without double-counting.
3. Income calculator separately displays revenue, each fee, expenses, net before tax, taxable profit, operating loss, estimated tax, and take-home. Negative net results remain visible as losses.
4. Platform-fee calculator supports manual entry and shows a verified official source/date only if current details are confirmed.
5. Quote generator supports business/client/project details, line items, currency, dates, notes, and payment terms; it previews and prints/exports via browser print.
6. Retainer calculator shows the monthly estimate and effective rates against included hours and expected hours, with reservation and adjustment assumptions explicit.
7. Every public calculator route contains distinct explanatory copy, a formula, an illustrative worked example, FAQs, and relevant internal links.
8. Shared navigation, visual language, form validation, error states, result states, and responsive layouts are consistent across pages.
9. SEO includes accurate per-route titles/descriptions, Open Graph text, robots directives, a route manifest, and a sitemap only after a verified public origin exists. Canonicals and absolute social URLs must not be guessed.
10. Accessibility covers semantic HTML, associated labels, contrast, keyboard control, visible focus, validation announcements, responsive touch targets, and reduced motion.

## Acceptance criteria

- All six tools calculate and explain results using the approved formulas.
- Normal, zero, boundary, empty, invalid, and loss cases are covered by tests or documented direct verification.
- All routes, internal links, forms, copy/print controls, and metadata are checked.
- Production/static build or route serving works and the project passes available lint/type/test/build checks.
- No secrets, client records, unnecessary network calls, fabricated claims, or paid dependencies are present.
- A separate independent product audit records findings, fixes, evidence, and unverified/blocked limitations.

## Conditional external delivery

Build and verify the WorkWorth preview first. Push only to a new private GitHub repository if existing authorization is available. Deploy only through the dedicated Railway account if already authorized and current official terms confirm zero-cost deployment without billing activation. Do not publish publicly or connect a domain without the applicable authorization. Record blockers and still deliver all independent project work.
