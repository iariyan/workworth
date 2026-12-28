#!/usr/bin/env python3
"""Generate WorkWorth's static pages. No third-party dependencies.

  python3 tools/build_site.py                 # preview build (noindex)
  python3 tools/build_site.py --site-url https://your-domain.example
  python3 tools/build_site.py --site-url https://... --adsense-id ca-pub-...

Without --site-url the site stays noindex with no canonical or sitemap:
guessing a production origin would poison search indexing. With it,
canonicals, Open Graph URLs, sitemap.xml and indexable robots are emitted.
--adsense-id additionally emits ads.txt, the AdSense loader and reserved
ad slots. Nothing loads from Google until that flag is supplied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guides import GUIDES  # noqa: E402
from site_data import CURRENCIES, TOOLS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# WorkWorth static generator. One Python file, no dependencies: it
# reads the tool/guide data and writes plain HTML into public/.
# Deliberately boring -- the site has to be rebuildable years from
# now with nothing but python3.

PUBLIC = ROOT / "public"
# Pinned so builds are reproducible (CI diff-checks generated output);
# bump when guide content is revised.
TODAY = date(2026, 12, 27)
YEAR = TODAY.year
FEE_CHECKED = "2026-12-27"
GITHUB_URL = "https://github.com/iariyan/workworth"
TOOL_BY_SLUG = {t["slug"]: t for t in TOOLS}

CUR = ("currency", "Currency", "currency", "Formatting only; no conversion is performed.", None, None, None, True)

# field tuple: name, label, type, help, step, min, max, required
FIELD_GROUPS = {
    "hourly": [
        ("Income goal", [CUR,
            ("takeHome", "Desired annual take-home", "number", "Personal income you want to keep after the estimated tax reserve.", "any", "0", None, True),
            ("expenses", "Annual business expenses", "number", "Software, hardware, insurance, workspace — a year of running costs.", "any", "0", None, True),
            ("benefits", "Annual benefits cost", "number", "Health cover, pension contributions and anything an employer would normally fund. Optional.", "any", "0", None, False),
            ("taxRate", "Estimated tax reserve (%)", "number", "Planning reserve on profit after expenses. Leave at 0 to skip.", "any", "0", "99.99", False),
            ("profitMarginRate", "Profit margin (%)", "number", "Buffer for slow months and late payers. Optional, but recommended.", "any", "0", "99.99", False)]),
        ("Working capacity", [
            ("workingWeeks", "Working weeks per year", "number", "After holidays and time off. 48 is a common starting point.", "1", "1", "52", True),
            ("daysPerWeek", "Working days per week", "number", "Typical range: 1 to 7.", "1", "1", "7", True),
            ("billableHoursPerDay", "Billable hours per day", "number", "Only hours clients pay for — not calls, admin or marketing.", "any", "0.25", "24", True)]),
    ],
    "project": [
        ("Project estimate", [CUR,
            ("baseHours", "Base work hours", "number", "Effort for the work itself, before separate revision rounds.", "any", "0", None, True),
            ("revisionHours", "Included revision hours", "number", "Only revisions not already counted in base hours.", "any", "0", None, False),
            ("hourlyRate", "Hourly rate", "number", "Your rate, or the result from the hourly rate calculator.", "any", "0", None, True),
            ("contingencyRate", "Contingency (%)", "number", "Allowance for surprises, applied to labor only.", "any", "0", "100", False),
            ("rushRate", "Rush adjustment (%)", "number", "For deadlines that displace other work. Applied to labor only.", "any", "0", "100", False),
            ("expenses", "Additional expenses", "number", "Travel, materials, licences — added after labor adjustments.", "any", "0", None, False)]),
        ("Commercial terms", [
            ("discountRate", "Discount (%)", "number", "Optional. Applied to the subtotal before tax.", "any", "0", "100", False),
            ("taxRate", "Tax / VAT (%)", "number", "Only if you charge it on top of the price.", "any", "0", "100", False),
            ("depositRate", "Deposit to start (%)", "number", "Share due before work begins. 50 is common.", "any", "0", "100", False)]),
    ],
    "income": [
        ("Revenue and fees", [CUR,
            ("grossRevenue", "Gross revenue", "number", "Revenue before fees and expenses, for one period.", "any", "0", None, True),
            ("platformRate", "Platform fee (%)", "number", "Marketplace commission that applies to you, or 0.", "any", "0", "100", False),
            ("platformFixed", "Platform fixed fee", "number", "Optional fixed charge in the selected currency.", "any", "0", None, False),
            ("processingRate", "Payment processing (%)", "number", "Card or processor percentage, or 0.", "any", "0", "100", False),
            ("processingFixed", "Processing fixed fee", "number", "The per-transaction fixed part, multiplied out for the period.", "any", "0", None, False)]),
        ("Costs", [
            ("expenses", "Business expenses", "number", "Costs for the same period as the revenue above.", "any", "0", None, True),
            ("taxRate", "Estimated tax rate (%)", "number", "Applied only to a positive result before tax.", "any", "0", "99.99", False)]),
    ],
    "fee": [
        ("Contract", [CUR,
            ("grossAmount", "Gross contract amount", "number", "The amount the fee is charged on.", "any", "0", None, True),
            ("feeRate", "Exact fee rate on your contract (%)", "number", "Shown on your offer before the contract starts. Official range: 0–15%. No default is assumed.", "any", "0", "15", True),
            ("fixedFee", "Additional fixed fee", "number", "Only if a separate fixed fee applies.", "any", "0", None, False),
            ("desiredNet", "…or: amount you want to keep", "number", "Optional gross-up. We work out what to charge so this amount survives the fee.", "any", "0", None, False)]),
    ],
    "platformfee": [
        ("Amount", [CUR,
            ("amount", "Amount", "number", "The job value or payment you want to compare across channels.", "any", "0", None, True)]),
        ("Channel rates — edit any that have changed", [
            ("fiverrRate", "Fiverr seller commission (%)", "number", "Preset: 20% (seller credited 80%). Verify on Fiverr's payment terms.", "any", "0", "100", False),
            ("stripeRate", "Stripe (%)", "number", "Preset: US standard 2.9%. Your country or plan may differ.", "any", "0", "100", False),
            ("stripeFixed", "Stripe fixed fee", "number", "Preset: $0.30 per transaction (US).", "any", "0", None, False),
            ("paypalRate", "PayPal goods & services (%)", "number", "Preset: US 2.99%. Checkout pricing differs.", "any", "0", "100", False),
            ("paypalFixed", "PayPal fixed fee", "number", "Preset: 0 for US goods & services.", "any", "0", None, False),
            ("upworkRate", "Upwork service fee (%)", "number", "Variable 0–15% per contract. 10 is only an editable example — enter yours.", "any", "0", "15", False),
            ("directRate", "Direct / bank transfer (%)", "number", "Your own invoicing route. Often 0, plus your time.", "any", "0", "100", False)]),
    ],
    "retainer": [
        ("Monthly capacity", [CUR,
            ("includedHours", "Included monthly hours", "number", "For deliverables, enter the equivalent effort in hours.", "any", "0.25", None, True),
            ("hourlyRate", "Hourly-equivalent rate", "number", "Baseline rate for the included work.", "any", "0", None, True),
            ("expectedHours", "Expected hours used", "number", "Optional. Shows a second effective rate for typical months.", "any", "0", None, False),
            ("reservedHours", "Capacity reserved", "number", "Time kept free for this client. Shown separately, not added to included hours.", "any", "0", None, False)]),
        ("Adjustments", [
            ("discountRate", "Commitment discount (%)", "number", "Reward for predictable monthly income.", "any", "0", "99.99", False),
            ("premiumRate", "Premium (%)", "number", "For priority access or scarce skills.", "any", "0", "100", False),
            ("overageHours", "Overage hours this month", "number", "Optional. Hours beyond the included amount.", "any", "0", None, False),
            ("overageRate", "Overage rate per hour", "number", "Leave empty to use the baseline rate. A premium is common.", "any", "0", None, False)]),
    ],
    "dayrate": [
        ("Your rate", [CUR,
            ("hourlyRate", "Hourly rate", "number", "Your current or target rate.", "any", "0", None, True),
            ("hoursPerDay", "Billable hours per day", "number", "What a 'day' honestly contains. Six is a defensible professional day.", "any", "0.25", "24", True),
            ("daysPerWeek", "Days per week", "number", "Days you offer for client work.", "1", "1", "7", True),
            ("workingWeeks", "Working weeks per year", "number", "After holidays and time off.", "1", "1", "52", True),
            ("utilizationRate", "Utilization (%)", "number", "Share of available days that actually get sold. Be honest.", "any", "0", "100", False)]),
    ],
    "rateraise": [
        ("The raise", [CUR,
            ("currentRate", "Current hourly rate", "number", "What existing clients pay now.", "any", "0", None, True),
            ("increaseRate", "Increase (%)", "number", "Or enter a target rate below instead.", "any", "0", "500", False),
            ("targetRate", "Target hourly rate", "number", "Optional. Overrides the percentage if filled in.", "any", "0", None, False),
            ("hoursPerMonth", "Billable hours per month", "number", "Across the clients this raise applies to.", "any", "0", None, False)]),
        ("For the email script", [
            ("clientName", "Client name", "text", "Used only in the script below. Never sent anywhere.", None, None, None, False),
            ("effectiveDate", "Effective from", "text", "For example: 1 February 2027.", None, None, None, False)]),
    ],
    "taxsetaside": [
        ("Each payment", [CUR,
            ("paymentAmount", "Typical payment amount", "number", "An average invoice or payout.", "any", "0", None, True),
            ("paymentsPerMonth", "Payments per month", "number", "How often payments like this land.", "any", "0.25", None, True),
            ("taxRate", "Tax reserve (%)", "number", "Your set-aside rate. An accountant can pin this down for your country.", "any", "0", "99.99", True),
            ("expenseRate", "Expense reserve (%)", "number", "For software, hardware and irregular costs. Optional.", "any", "0", "99.99", False)]),
    ],
    "latefee": [
        ("Overdue invoice", [CUR,
            ("invoiceAmount", "Invoice amount", "number", "The unpaid total.", "any", "0", None, True),
            ("monthlyRate", "Monthly late-fee rate (%)", "number", "The rate in your agreed terms, e.g. 1.5 for 1.5% per month.", "any", "0", "100", False),
            ("daysLate", "Days overdue", "number", "Days since the due date.", "1", "0", None, True),
            ("graceDays", "Grace period (days)", "number", "Days after the due date before fees start.", "1", "0", None, False),
            ("flatFee", "Flat late fee", "number", "Optional fixed charge from your terms.", "any", "0", None, False)]),
        ("For the reminder script", [
            ("clientName", "Client name", "text", "Used only in the script below.", None, None, None, False),
            ("invoiceRef", "Invoice reference", "text", "For example: invoice 2026-014.", None, None, None, False)]),
    ],
    "billable": [
        ("Rate and rounding", [CUR,
            ("hourlyRate", "Hourly rate", "number", "Used for the amount to bill and effective rate.", "any", "0", None, True),
            ("roundingMinutes", "Rounding increment", "rounding", "Only if your contract specifies one.", None, None, None, False)]),
    ],
}



def esc(value) -> str:
    return escape(str(value), quote=True)


def field_html(kind: str, field: tuple) -> str:
    name, label, input_type, help_text, step, minimum, maximum, required = field
    ident = f"{kind}-{name}"
    described = f"{ident}-help {ident}-error"
    req = " required" if required else ""
    mark = ' <span class="required-mark" aria-hidden="true">*</span>' if required else ""
    if input_type == "currency":
        options = "".join(f'<option value="{code}">{esc(text)}</option>' for code, text in CURRENCIES)
        control = f'<select id="{ident}" name="{name}" data-field="{name}" aria-describedby="{described}"{req}>{options}</select>'
    elif input_type == "rounding":
        options = "".join(
            f'<option value="{v}">{t}</option>'
            for v, t in [("0", "No rounding"), ("6", "6 minutes (0.1 h)"), ("15", "15 minutes"), ("30", "30 minutes")]
        )
        control = f'<select id="{ident}" name="{name}" data-field="{name}" aria-describedby="{described}">{options}</select>'
    elif input_type == "text":
        control = f'<input id="{ident}" name="{name}" data-field="{name}" type="text" autocomplete="off" aria-describedby="{described}" aria-invalid="false"{req}>'
    else:
        attrs = f' step="{step}"' if step else ""
        attrs += f' min="{minimum}"' if minimum is not None else ""
        attrs += f' max="{maximum}"' if maximum is not None else ""
        control = (f'<input id="{ident}" name="{name}" data-field="{name}" type="number" '
                   f'inputmode="decimal"{attrs} aria-describedby="{described}" aria-invalid="false"{req}>')
    return (f'<div class="field"><label for="{ident}">{esc(label)}{mark}</label>{control}'
            f'<p class="field-help" id="{ident}-help">{esc(help_text)}</p>'
            f'<p class="field-error" id="{ident}-error" hidden></p></div>')


def text_field(kind, name, label, help_text, required=False, wide=False, textarea=False, rows=3, input_type="text"):
    ident = f"{kind}-{name}"
    req = " required" if required else ""
    mark = ' <span class="required-mark" aria-hidden="true">*</span>' if required else ""
    described = f"{ident}-help {ident}-error" if help_text else f"{ident}-error"
    if textarea:
        control = f'<textarea id="{ident}" name="{name}" data-field="{name}" rows="{rows}" aria-describedby="{described}" aria-invalid="false"{req}></textarea>'
    else:
        control = f'<input id="{ident}" name="{name}" data-field="{name}" type="{input_type}" autocomplete="off" aria-describedby="{described}" aria-invalid="false"{req}>'
    help_html = f'<p class="field-help" id="{ident}-help">{esc(help_text)}</p>' if help_text else ""
    cls = "field field-wide" if wide else "field"
    return (f'<div class="{cls}"><label for="{ident}">{esc(label)}{mark}</label>{control}'
            f'{help_html}<p class="field-error" id="{ident}-error" hidden></p></div>')


def line_item_row(index: int) -> str:
    return (
        f'<div class="line-item" data-line-item>'
        f'<div class="field"><label for="line-description-{index}">Description</label>'
        f'<input id="line-description-{index}" data-line-description required aria-invalid="false"></div>'
        f'<div class="field"><label for="line-quantity-{index}">Quantity</label>'
        f'<input id="line-quantity-{index}" data-line-quantity type="number" min="0.01" step="any" inputmode="decimal" value="1" required aria-invalid="false"></div>'
        f'<div class="field"><label for="line-price-{index}">Unit price</label>'
        f'<input id="line-price-{index}" data-line-price type="number" min="0" step="any" inputmode="decimal" required aria-invalid="false"></div>'
        f'<button class="remove-line" type="button" data-remove-line aria-label="Remove line item {index}">Remove</button></div>'
    )


def document_form(kind: str) -> str:
    """Quote and invoice share one document builder with different fields."""
    is_invoice = kind == "invoice"
    doc = "Invoice" if is_invoice else "Quote"
    currency_options = "".join(f'<option value="{c}">{esc(t)}</option>' for c, t in CURRENCIES)
    number_field = text_field(kind, "docNumber", f"{doc} number",
                              "For example: " + ("2026-014." if is_invoice else "Q-2026-014."))
    date_label = "Issue date" if is_invoice else "Quote date"
    second_date = (
        text_field(kind, "dueDate", "Due date", "The date payment is due. A real date beats 'on receipt'.", required=True, input_type="date")
        if is_invoice else
        text_field(kind, "expirationDate", "Valid through", "After this date the price can change. 30 days is common.", required=True, input_type="date")
    )
    paid_field = ""
    if is_invoice:
        paid_field = ('<div class="field"><label for="invoice-amountPaid">Amount already paid</label>'
                      '<input id="invoice-amountPaid" name="amountPaid" data-field="amountPaid" type="number" min="0" step="any" inputmode="decimal" aria-describedby="invoice-amountPaid-help invoice-amountPaid-error" aria-invalid="false">'
                      '<p class="field-help" id="invoice-amountPaid-help">Deposit or partial payment already received.</p>'
                      '<p class="field-error" id="invoice-amountPaid-error" hidden></p></div>')
    return f'''<form class="calculator-form quote-form" data-calculator="{kind}" novalidate>
<fieldset><legend>{doc} details</legend><div class="field-grid">
{text_field(kind, "freelancerName", "Your name or business", "Shown as the sender.", required=True)}
{text_field(kind, "clientName", "Client name", "The person or organisation receiving it.", required=True)}
{text_field(kind, "projectName", "Project title", "A short name for the work.", required=True)}
{number_field}
<div class="field"><label for="{kind}-currency">Currency</label>
<select id="{kind}-currency" name="currency" data-field="currency">{currency_options}</select>
<p class="field-help">Formatting only; no conversion.</p></div>
{text_field(kind, "projectDescription", "Scope / description", "What is included — and, just as usefully, what is not.", wide=True, textarea=True)}
{text_field(kind, "docDate", date_label, "", required=True, input_type="date")}
{second_date}
</div></fieldset>
<fieldset><legend>Line items</legend>
<p class="field-help">Itemize the work. Totals recalculate in this browser as you type.</p>
<div class="line-items" data-line-items>{line_item_row(1)}</div>
<button class="button button-secondary" type="button" data-add-line>Add a line item</button></fieldset>
<fieldset><legend>Totals and terms</legend><div class="field-grid">
<div class="field"><label for="{kind}-discountRate">Discount (%)</label>
<input id="{kind}-discountRate" name="discountRate" data-field="discountRate" type="number" min="0" max="100" step="any" inputmode="decimal" aria-describedby="{kind}-discountRate-help {kind}-discountRate-error" aria-invalid="false">
<p class="field-help" id="{kind}-discountRate-help">Applied to the subtotal before tax.</p>
<p class="field-error" id="{kind}-discountRate-error" hidden></p></div>
<div class="field"><label for="{kind}-taxRate">Tax / VAT (%)</label>
<input id="{kind}-taxRate" name="taxRate" data-field="taxRate" type="number" min="0" max="100" step="any" inputmode="decimal" aria-describedby="{kind}-taxRate-help {kind}-taxRate-error" aria-invalid="false">
<p class="field-help" id="{kind}-taxRate-help">Only if you charge it. Leave at 0 otherwise.</p>
<p class="field-error" id="{kind}-taxRate-error" hidden></p></div>
{paid_field}
{text_field(kind, "paymentTerms", "Payment terms", "For example: 50% to begin; balance within 14 days of delivery.", textarea=True, rows=2)}
{text_field(kind, "notes", "Notes", "Optional details, exclusions or next steps.", textarea=True, rows=2)}
</div></fieldset>
<div class="form-actions"><button class="button button-primary" type="submit">Update preview</button>
<button class="button button-secondary" type="button" data-load-example>Load example</button>
<button class="text-button" type="reset">Clear</button></div>
<p class="sample-status" data-sample-status role="status"></p>
<p class="privacy-note">This document is built in your browser. Client details are not sent to a server or saved unless you press Save.</p>
</form>'''


def entry_row(index: int) -> str:
    return (
        f'<div class="entry-row" data-entry>'
        f'<div class="field"><label for="entry-desc-{index}">What was it?</label>'
        f'<input id="entry-desc-{index}" data-entry-description placeholder="Client work, admin, calls…"></div>'
        f'<div class="field"><label for="entry-hours-{index}">Hours</label>'
        f'<input id="entry-hours-{index}" data-entry-hours type="number" min="0" step="any" inputmode="decimal" required aria-invalid="false"></div>'
        f'<label class="entry-billable"><input type="checkbox" data-entry-billable checked> Billable</label>'
        f'<button class="remove-line" type="button" data-remove-entry aria-label="Remove entry {index}">Remove</button></div>'
    )


def form_html(kind: str) -> str:
    if kind in ("quote", "invoice"):
        return document_form(kind)
    groups = FIELD_GROUPS[kind]
    markup = "".join(
        f'<fieldset><legend>{esc(legend)}</legend><div class="field-grid">'
        + "".join(field_html(kind, f) for f in fields) + "</div></fieldset>"
        for legend, fields in groups
    )
    entries = ""
    if kind == "billable":
        entries = (f'<fieldset><legend>Time entries</legend>'
                   f'<p class="field-help">One row per block of work. Untick Billable for admin, marketing and other unpaid time.</p>'
                   f'<div class="line-items" data-entries>{entry_row(1)}{entry_row(2)}</div>'
                   f'<button class="button button-secondary" type="button" data-add-entry>Add an entry</button></fieldset>')
    return f'''<form class="calculator-form" data-calculator="{kind}" novalidate>
{markup}{entries}
<div class="form-actions"><button class="button button-primary" type="submit">Calculate</button>
<button class="button button-secondary" type="button" data-load-example>Load example</button>
<button class="text-button" type="reset">Clear inputs</button></div>
<p class="sample-status" data-sample-status role="status"></p>
</form>'''


def header(current: str = "") -> str:
    links = [("Tools", "/tools/"), ("Guides", "/guides/"), ("About", "/about/"), ("Contact", "/contact/")]
    nav = "".join(
        f'<a href="{path}"{" aria-current=\"page\"" if current == path else ""}>{label}</a>'
        for label, path in links
    )
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="header-inner">
<a class="wordmark" href="/" aria-label="WorkWorth home"><span class="wordmark-mark" aria-hidden="true">W</span><span>WorkWorth</span></a>
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav"><span>Menu</span><svg aria-hidden="true" viewBox="0 0 20 20"><path d="M3 5h14M3 10h14M3 15h14"/></svg></button>
<nav id="primary-nav" class="primary-nav" aria-label="Main navigation">{nav}
<a class="nav-cta" href="/hourly-rate-calculator/">Start with your rate</a>
<button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch colour theme" aria-pressed="false">
<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20 13.2A8.5 8.5 0 1 1 10.8 4a7 7 0 0 0 9.2 9.2Z"/></svg></button>
</nav></div></header>'''


def footer() -> str:
    tool_links = "".join(f'<a href="/{t["slug"]}/">{esc(t["name"])}</a>' for t in TOOLS)
    guide_links = "".join(f'<a href="/guides/{g["slug"]}/">{esc(g["h1"])}</a>' for g in GUIDES)
    return f'''<footer class="site-footer"><div class="footer-main">
<div class="footer-brand"><a class="wordmark" href="/"><span class="wordmark-mark" aria-hidden="true">W</span><span>WorkWorth</span></a>
<p>Know your worth. Price your work.</p>
<p class="footer-note">Free calculators for freelancers. Your numbers stay in your browser — no account, no upload.</p>
<p class="footer-note">Planning estimates only, not tax, legal or financial advice.</p></div>
<div class="footer-tools"><h2>Tools</h2><nav aria-label="Calculator tools">{tool_links}</nav></div>
<div class="footer-col"><h2>Guides</h2><nav aria-label="Guides">{guide_links}</nav></div>
<div class="footer-col"><h2>WorkWorth</h2><nav aria-label="About WorkWorth">
<a href="/about/">About</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a>
<a href="/terms/">Terms &amp; disclaimer</a><a href="/cookies/">Cookies &amp; local storage</a>
<a href="{GITHUB_URL}" rel="noopener">Source on GitHub</a></nav></div>
</div>
<div class="footer-bottom"><span>© {YEAR} WorkWorth</span>
<span>Clear assumptions. Better estimates.</span></div></footer>'''


def ad_slot(adsense_id: str | None, slot_name: str) -> str:
    """Reserved, labelled slot. Rendered only when AdSense is configured,
    so the layout never carries empty boxes before monetisation."""
    if not adsense_id:
        return ""
    return (f'<aside class="ad-slot" aria-label="Advertisement"><span class="ad-slot-label">Advertisement</span>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{esc(adsense_id)}" '
            f'data-ad-slot="{esc(slot_name)}" data-ad-format="auto" data-full-width-responsive="true"></ins></aside>')


def tool_card(tool: dict, index: int, feature: bool = False) -> str:
    cls = "tool-card tool-card-feature" if feature else "tool-card"
    return (f'<a class="{cls}" href="/{tool["slug"]}/" data-tool-card '
            f'data-category="{esc(tool["category"])}" data-search="{esc((tool["name"] + " " + tool["category"] + " " + tool["intro"]).lower())}">'
            f'<span class="tool-number">{index:02d} · {esc(tool["category"])}</span>'
            f'<strong>{esc(tool["name"])}</strong><small>{esc(tool["intro"].split(". ")[0])}.</small>'
            f'<span class="tool-link">Open tool <span aria-hidden="true">→</span></span></a>')


def directory(tools: list[dict]) -> str:
    categories = ["All"] + sorted({t["category"] for t in tools})
    chips = "".join(
        f'<button type="button" class="filter-chip" data-filter="{esc(c)}" aria-pressed="{"true" if c == "All" else "false"}">{esc(c)}</button>'
        for c in categories
    )
    cards = "".join(tool_card(t, i + 1, feature=(i == 0)) for i, t in enumerate(tools))
    return f'''<div class="tool-directory" data-directory>
<div class="directory-tools">
<div class="field directory-search"><label for="tool-search">Search tools</label>
<input id="tool-search" type="search" data-tool-search placeholder="Try “retainer”, “fee”, “invoice”…" autocomplete="off"></div>
<div class="filter-chips" role="group" aria-label="Filter by category">{chips}</div></div>
<div class="tool-grid">{cards}</div>
<p class="directory-empty" data-directory-empty hidden>No tool matches that yet. Try a shorter word — or start with the hourly rate calculator.</p>
</div>'''


def home_body(adsense_id) -> str:
    guide_cards = "".join(
        f'<a class="guide-card" href="/guides/{g["slug"]}/"><span class="tool-number">Guide</span>'
        f'<strong>{esc(g["h1"])}</strong><small>{esc(g["intro"].split(". ")[0])}.</small>'
        f'<span class="tool-link">Read the guide <span aria-hidden="true">→</span></span></a>'
        for g in GUIDES[:3]
    )
    return f'''<section class="hero home-hero"><div class="hero-copy">
<p class="eyebrow">Free tools for independent work</p>
<h1>Know your worth.<br><span>Price your work.</span></h1>
<p class="hero-intro">Most pricing advice tells you to look at what other freelancers charge. These tools start from the other end: what you want to earn, what your costs are, and how many hours you can actually bill.</p>
<div class="hero-actions"><a class="button button-primary" href="/hourly-rate-calculator/">Calculate my hourly rate</a>
<a class="text-link" href="/tools/">Browse all {len(TOOLS)} tools</a></div>
<p class="micro-trust">Free, no account, and your numbers never leave this tab.</p></div>
<aside class="mini-calc" aria-label="Quick hourly rate estimate">
<p class="note-label">Quick check · illustrative</p>
<div class="field"><label for="mini-takehome">Take-home goal per year ($)</label>
<input id="mini-takehome" data-mini="takeHome" type="number" min="0" step="1000" value="60000" inputmode="numeric"></div>
<div class="field"><label for="mini-hours">Billable hours per week</label>
<input id="mini-hours" data-mini="hours" type="range" min="5" max="40" step="1" value="30">
<p class="field-help"><span data-mini-hours-label>30</span> billable hours a week, 48 weeks a year</p></div>
<div class="mini-calc-result"><span>Before expenses &amp; tax, that is roughly</span>
<strong data-mini-result>$41.67<span>/hr</span></strong></div>
<p class="note-caption">The full calculator adds expenses, benefits, tax reserve and margin.</p>
<a class="text-link" href="/hourly-rate-calculator/">Do it properly →</a></aside></section>

<section class="section-section intro-band"><div class="section-kicker"><span>Start with the math</span></div>
<div><h2>Why start from your own numbers?</h2>
<p>Because someone else's rate tells you nothing about your rent, your tax bill or how many weeks you take off. Put your own figures in, change one, and see what it does to the result. That's really all this site does — the formulas are printed on every page so you can check the working.</p></div></section>

<section id="tools" class="section-section tool-index"><div class="section-kicker"><span>The toolkit</span></div>
<div class="tool-index-content"><header class="section-heading"><h2>The tools</h2>
<p>Use whichever one you need. If you save a rate in one, the others pick it up, so you don't type the same number five times.</p></header>
{directory(TOOLS)}</div></section>

{ad_slot(adsense_id, "home-mid")}

<section class="section-section workflow-section"><div class="section-kicker"><span>How it chains together</span></div>
<div><header class="section-heading"><h2>How they fit together</h2></header>
<ol class="workflow">
<li><a href="/hourly-rate-calculator/"><strong>Set the rate</strong><span>Income goal in, hourly rate out.</span></a></li>
<li><a href="/freelance-project-pricing-calculator/"><strong>Price the project</strong><span>Hours, revisions, contingency, deposit.</span></a></li>
<li><a href="/freelance-quote-generator/"><strong>Send the quote</strong><span>Itemised, dated, with an expiry.</span></a></li>
<li><a href="/freelance-invoice-generator/"><strong>Invoice it</strong><span>Same line items, balance due shown.</span></a></li>
<li><a href="/tax-set-aside-calculator/"><strong>Keep the tax aside</strong><span>Move the reserve the day money lands.</span></a></li>
</ol></div></section>

<section class="section-section guide-preview"><div class="section-kicker"><span>Guides</span></div>
<div><header class="section-heading"><h2>Guides</h2>
<p>Longer explanations for when a calculator alone isn't enough, with the numbers worked through step by step.</p></header>
<div class="guide-list">{guide_cards}</div>
<p><a class="text-link" href="/guides/">All guides →</a></p></div></section>

<section class="section-section method-strip"><div class="section-kicker"><span>Principles</span></div>
<div class="method-cards">
<article class="method-card method-card-large"><h2>Nothing hidden</h2>
<p>Every formula is on the page. Examples say they're examples. Fee presets link to the platform's own pricing page with the date they were last checked, and you can overwrite them when they change.</p></article>
<article class="method-card"><h2>Your numbers stay yours</h2>
<p>There's no server collecting this. Saved scenarios sit in your browser's local storage and you can delete them whenever.</p></article>
<article class="method-card"><h2>It's a starting point</h2>
<p>A calculator can't tell you what a client will pay. It can tell you what you need to charge for the work to be worth it, which is the part people usually skip.</p></article>
</div></section>

<section class="closing-cta"><div class="closing-cta-inner"><p class="eyebrow">Start here</p>
<h2>Work out your rate first. Everything else builds on it.</h2>
<a class="button button-light" href="/hourly-rate-calculator/">Start with the hourly rate tool</a></div></section>'''


def result_markup(kind: str) -> str:
    actions = '''<div class="result-actions">
<button class="button button-secondary copy-button" type="button" data-copy-result>Copy breakdown</button>
<button class="button button-secondary copy-button" type="button" data-share-link>Copy share link</button>
<button class="button button-secondary copy-button" type="button" data-save-scenario>Save scenario</button>
<button class="button button-secondary copy-button" type="button" data-download-csv>Download CSV</button>
</div><p class="copy-status" data-copy-status role="status"></p>
<div class="saved-scenarios" data-saved-scenarios hidden><h3>Saved on this device</h3>
<ul data-saved-list></ul></div>'''
    if kind in ("quote", "invoice"):
        doc = "Invoice" if kind == "invoice" else "Quote"
        convert = ('<a class="button button-secondary" href="/freelance-invoice-generator/" data-convert-invoice>Turn into invoice</a>'
                   if kind == "quote" else
                   '<a class="button button-secondary" href="/late-fee-calculator/">Chase a late payment</a>')
        return f'''<div class="result-empty" data-result-empty><span class="empty-rule" aria-hidden="true"></span>
<p>Complete the required details and the {doc.lower()} builds itself here.</p></div>
<div class="result-error" data-result-error role="alert" hidden></div>
<div class="quote-preview" data-quote-preview hidden><div class="quote-paper">
<div class="quote-paper-top"><span class="quote-paper-brand" data-preview-brand>{doc}</span><span data-preview-number></span></div>
<h3 data-preview-project></h3><p class="quote-description" data-preview-description hidden></p>
<div class="quote-parties"><div><span>From</span><strong data-preview-freelancer></strong></div>
<div><span>Prepared for</span><strong data-preview-client></strong></div>
<div><span>{doc} date</span><strong data-preview-date></strong></div>
<div><span data-preview-second-label>Valid through</span><strong data-preview-second-date></strong></div></div>
<div class="quote-table-wrap"><table class="quote-table"><thead><tr><th>Item</th><th>Qty</th><th>Unit price</th><th>Total</th></tr></thead>
<tbody data-preview-items></tbody>
<tfoot data-preview-totals></tfoot></table></div>
<div class="quote-terms" data-preview-terms-wrap></div>
<p class="quote-private-note">Prepared with WorkWorth in the sender's browser.</p></div>
<div class="quote-actions"><button class="button button-primary" type="button" data-print-quote>Print or save as PDF</button>
{convert}</div>
{actions}</div>'''
    return f'''<div class="result-empty" data-result-empty><span class="empty-rule" aria-hidden="true"></span>
<p>Enter your assumptions, or load the labelled example, and the breakdown appears here.</p></div>
<div class="result-error" data-result-error role="alert" hidden></div>
<div class="result-content" data-result-content hidden>
<p class="result-overline" data-result-overline></p>
<p class="result-primary" data-result-primary></p>
<p class="result-subtitle" data-result-subtitle></p>
<dl class="result-details" data-result-details></dl>
<p class="result-footnote" data-result-footnote></p>
<div class="script-block" data-script-block hidden><h3 data-script-title></h3>
<p class="script-text" data-script-text></p>
<button class="button button-secondary copy-button" type="button" data-copy-script>Copy script</button></div>
{actions}</div>'''


def faq_html(faqs) -> str:
    items = "".join(
        f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs
    )
    return (f'<section class="faq-section"><div class="section-kicker"><span>Questions</span></div>'
            f'<div class="faq-list">{items}</div></section>')


def related_html(slugs) -> str:
    cards = []
    for slug in slugs:
        t = TOOL_BY_SLUG[slug]
        cards.append(f'<a href="/{slug}/"><span class="related-kicker">{esc(t["category"])}</span>'
                     f'<strong>{esc(t["name"])}</strong><small>{esc(t["intro"].split(". ")[0])}.</small>'
                     f'<span class="tool-arrow" aria-hidden="true">→</span></a>')
    return (f'<section class="related-section"><div class="section-kicker"><span>Keep going</span></div>'
            f'<div class="related-links">{"".join(cards)}</div></section>')


def tool_body(tool: dict, adsense_id) -> str:
    kind = tool["kind"]
    source_note = ""
    if tool.get("source"):
        label, url, note = tool["source"]
        source_note = (f'<aside class="source-note"><span class="source-label">Official source · checked {FEE_CHECKED}</span>'
                       f'<p>{esc(note)} Rates change — verify before quoting.</p>'
                       f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)} '
                       f'<span aria-hidden="true">↗</span></a></aside>')
    return f'''<section class="calculator-section" aria-label="{esc(tool["name"])}">
<div class="tool-layout"><div class="tool-input-column">
<div class="tool-panel-top"><div><span class="panel-index">{esc(tool["category"])}</span><h2>Your assumptions</h2></div>
<span class="panel-state">Calculated in this browser</span></div>
{source_note}{form_html(kind)}</div>
<section class="result-panel" aria-labelledby="result-heading">
<div class="result-panel-top"><div><span class="panel-index">Breakdown</span><h2 id="result-heading">Your estimate</h2></div>
<span class="result-mark" aria-hidden="true">W.</span></div>
<div aria-live="polite" data-result-announcer class="visually-hidden"></div>
{result_markup(kind)}</section></div></section>
{ad_slot(adsense_id, "tool-below-calculator")}
<section class="method-section"><div class="section-kicker"><span>How it works</span></div>
<div class="method-copy"><div><h2>Show the working, not just the answer.</h2><p>{esc(tool["explanation"])}</p></div>
<div class="formula-block"><span class="formula-label">Formula</span><p>{esc(tool["formula"])}</p></div>
<div class="example-block"><span class="formula-label">Worked example</span><p>{esc(tool["example"])}</p></div>
</div></section>
{faq_html(tool["faqs"])}
{related_html(tool["related"])}'''


def guides_index_body() -> str:
    cards = "".join(
        f'<a class="guide-card" href="/guides/{g["slug"]}/"><span class="tool-number">Guide · {reading_minutes(g)} min</span>'
        f'<strong>{esc(g["h1"])}</strong><small>{esc(g["intro"])}</small>'
        f'<span class="tool-link">Read the guide <span aria-hidden="true">→</span></span></a>'
        for g in GUIDES
    )
    return f'''<section class="section-section"><div class="section-kicker"><span>Guides</span></div>
<div><header class="section-heading"><h2>Pricing, explained plainly.</h2>
<p>Each guide ends where a calculator begins: read the reasoning, then run your own numbers.</p></header>
<div class="guide-list guide-list-full">{cards}</div></div></section>'''


def reading_minutes(guide: dict) -> int:
    words = len(guide["intro"].split())
    for section in guide["sections"]:
        words += sum(len(p.split()) for p in section["paras"])
        words += sum(len(b.split()) for b in section.get("bullets", []))
    return max(2, round(words / 200))


def guide_body(guide: dict, adsense_id) -> str:
    toc = "".join(
        f'<li><a href="#s{i + 1}">{esc(s["h2"])}</a></li>' for i, s in enumerate(guide["sections"])
    )
    sections = []
    for i, section in enumerate(guide["sections"]):
        paras = "".join(f"<p>{esc(p)}</p>" for p in section["paras"])
        bullets = ""
        if section.get("bullets"):
            bullets = "<ul>" + "".join(f"<li>{esc(b)}</li>" for b in section["bullets"]) + "</ul>"
        sections.append(f'<section id="s{i + 1}"><h2>{esc(section["h2"])}</h2>{paras}{bullets}</section>')
        if i == 1:
            sections.append(ad_slot(adsense_id, "guide-mid"))
    return f'''<div class="guide-layout">
<aside class="guide-toc"><p class="panel-index">On this page</p><ol>{toc}</ol>
<p class="article-meta">{reading_minutes(guide)} minute read · Updated {TODAY.isoformat()}</p></aside>
<article class="prose guide-article"><p class="guide-lede">{esc(guide["intro"])}</p>
{"".join(sections)}</article></div>
{faq_html(guide["faq"])}
{related_html(guide["tools"])}'''


def info_body(kind: str, adsense_id) -> str:
    if kind == "about":
        inner = f'''<section><h2>Why WorkWorth exists</h2>
<p>Freelance prices are shaped by more than the hours spent on a task. Time off, non-billable work, platform fees, expenses, revisions and reserved capacity all decide what a sustainable rate looks like — and most pricing advice skips straight past them to "charge what the market bears".</p>
<p>WorkWorth does the arithmetic in the open. Every tool prints its formula, labels its example as illustrative, and links fee presets to the official source with the date they were checked. If a number cannot be sourced, you type it in yourself.</p></section>
<section><h2>Who builds it</h2>
<p>WorkWorth is built and maintained by <a href="https://iariyan.cv" rel="noopener">Ariyan Farehi</a>, an electrical engineering student at the University of Yazd who builds practical software tools. The source code is public on <a href="{GITHUB_URL}" rel="noopener">GitHub</a> — you can read exactly how every calculator works, and report problems there.</p></section>
<section><h2>What the tools do — and do not do</h2>
<p>They provide deterministic planning estimates from numbers you enter. They do not convert currencies, know your market, calculate your local tax obligation, or guarantee a client will accept a quote. There are no accounts and no saved client records on a server, because there is no server-side app at all: the site is static files and your browser does the work.</p>
<p>Start with the <a href="/hourly-rate-calculator/">hourly rate calculator</a>, or read <a href="/guides/how-to-calculate-freelance-hourly-rate/">how the rate is built</a> first.</p></section>'''
        aside = "Plain language. Visible formulas. Editable assumptions."
    elif kind == "contact":
        inner = f'''<section><h2>The fastest way to reach us</h2>
<p>WorkWorth is maintained in the open. Bug reports, wrong fee rates, and feature requests belong in the <a href="{GITHUB_URL}/issues" rel="noopener">GitHub issue tracker</a> — that is where they get seen, answered and fixed, and you can follow the outcome.</p>
<p>There is deliberately no contact form here: a form would need a server to receive it, and this site has none. An address that nobody monitors would be worse than none.</p></section>
<section><h2>Before you post</h2>
<p>Issues are public. Do not include client names, invoice details, payment information or anything else private. A calculator problem can almost always be described with round example numbers instead of your real ones.</p></section>
<section><h2>Found a wrong fee?</h2>
<p>Platform rates change. If a preset here no longer matches the provider's official pricing page, open an issue with a link to the official page and it will be corrected and re-dated.</p></section>'''
        aside = "Real channels only. No form that goes nowhere."
    elif kind == "privacy":
        inner = '''<section><h2>The short version</h2>
<p>Calculator inputs and document details are processed in your browser. WorkWorth has no accounts, no database and no application server receiving your numbers. Nothing you type into a calculator is uploaded.</p></section>
<section><h2>What is stored on your device</h2>
<p>Three things, all in your browser's local storage and all under your control: your colour-theme choice; scenarios you explicitly save with the Save button; and, if you calculate an hourly rate, that rate so other tools can prefill it. Clearing your browser's site data deletes all of it. The <a href="/cookies/">cookies &amp; local storage page</a> lists each item.</p>
<p>Share links are only created when you press the share button, and the inputs sit in the part of the URL after the # sign, which browsers do not send to the server. Anyone you send the link to can still see those numbers, so treat a share link like the figures it contains. Just calculating does not put anything in your address bar or history.</p></section>
<section><h2>Hosting and technical logs</h2>
<p>The site is static files served by a hosting provider, which may process standard technical logs (IP address, browser type, pages requested) to operate and secure the service. WorkWorth itself runs no analytics and sets no tracking cookies.</p></section>
<section><h2>Advertising</h2>
<p>If advertising is enabled on this site in future, ads will be served by Google AdSense. Google and its partners may use cookies to serve ads based on your visits to this and other sites. You can opt out of personalised advertising in <a href="https://adssettings.google.com" rel="noopener">Google Ads Settings</a>. This page will be updated before any ad code is switched on, and ad slots are labelled "Advertisement".</p></section>
<section><h2>External links and fonts</h2>
<p>Pages link out to official sources (for example Upwork's pricing page) and load typefaces from Google Fonts, which means your browser requests font files from Google's servers. Opening an external link takes you to that provider's own privacy terms.</p></section>
<section><h2>Contact</h2>
<p>Questions about this page can be raised in the <a href="https://github.com/iariyan/workworth/issues" rel="noopener">GitHub issue tracker</a>. Do not post private financial details there.</p></section>'''
        aside = "Browser-first calculations. No quote submission form."
    elif kind == "terms":
        inner = '''<section><h2>Estimates, not advice</h2>
<p>WorkWorth provides planning estimates from numbers you enter. Nothing on this site is tax, legal, accounting or financial advice, and no result is a guarantee of income, a market rate, or a client's acceptance. Tax rules, fee schedules and late-payment law vary by country and change over time; verify anything that matters with the official source or a qualified professional.</p></section>
<section><h2>Your responsibility</h2>
<p>You are responsible for the figures you enter, the prices you quote, and the documents you send. Check totals before sending a quote or invoice, especially after editing line items. Documents generated here are templates you complete, not contracts reviewed by a lawyer.</p></section>
<section><h2>Fee information</h2>
<p>Platform fee presets are taken from each provider's official pricing pages and dated on the page where they appear. Providers change fees without notice to us. The editable fields exist so you can enter the rate that actually applies to your account or contract.</p></section>
<section><h2>Availability</h2>
<p>The site is provided as-is, free of charge, without warranties of any kind. Tools may change or be removed. Saved scenarios live in your browser; clearing site data deletes them, and WorkWorth cannot recover them.</p></section>
<section><h2>Trademarks</h2>
<p>Upwork, Fiverr, Stripe, PayPal and other names belong to their owners. WorkWorth is not affiliated with or endorsed by any of them; names are used only to identify whose fee is being estimated.</p></section>'''
        aside = "Read this once. It is short on purpose."
    else:  # cookies
        inner = '''<section><h2>What WorkWorth stores</h2>
<p>WorkWorth sets no cookies of its own and runs no analytics. It uses your browser's local storage for three functional items:</p>
<ul>
<li><strong>Theme</strong> — remembers light or dark mode.</li>
<li><strong>Saved scenarios</strong> — calculator inputs you explicitly save, so you can reload or compare them.</li>
<li><strong>Your rate</strong> — the hourly rate you calculated, used to prefill other tools.</li>
</ul>
<p>None of this leaves your device. Deleting the site's data in your browser settings removes all of it.</p></section>
<section><h2>Third parties</h2>
<p>Typefaces are loaded from Google Fonts. If advertising is enabled in future, Google AdSense may set cookies for ad delivery and measurement, including personalised ads where permitted. That change will be announced on the <a href="/privacy/">privacy page</a> before it happens, with consent controls where the law requires them.</p></section>
<section><h2>Share links</h2>
<p>A share link carries calculator inputs after the # in the URL, and only exists if you press the share button. It is not a cookie, but the numbers travel with the link — worth knowing before you paste one into a public place.</p></section>'''
        aside = "No tracking cookies. Three functional items, listed in full."
    return (f'<div class="info-layout"><aside class="info-aside"><p>{esc(aside)}</p></aside>'
            f'<div class="prose">{inner}</div></div>')


def asset_version() -> str:
    digest = hashlib.sha256()
    for rel in ("assets/css/site.css", "assets/js/app.mjs", "assets/js/calculators.mjs"):
        path = PUBLIC / rel
        if path.exists():
            digest.update(path.read_bytes())
    return digest.hexdigest()[:10]


def json_ld(page: dict, origin: str | None) -> str:
    base = origin or ""
    graph = []
    if page["kind"] == "home":
        graph.append({"@type": "WebSite", "name": "WorkWorth",
                      "url": base + "/", "description": page["description"]})
        graph.append({"@type": "Organization", "name": "WorkWorth",
                      "url": base + "/", "sameAs": [GITHUB_URL]})
    if page.get("tool"):
        tool = page["tool"]
        graph.append({
            "@type": "WebApplication", "name": tool["name"],
            "applicationCategory": "FinanceApplication", "operatingSystem": "Any",
            "url": base + page["path"], "description": tool["description"],
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "featureList": "Runs entirely in the browser; no account required.",
        })
    faqs = page.get("faqs")
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    if page.get("guide"):
        guide = page["guide"]
        graph.append({"@type": "Article", "headline": guide["h1"],
                      "description": guide["description"], "url": base + page["path"],
                      "dateModified": TODAY.isoformat(),
                      "author": {"@type": "Organization", "name": "WorkWorth"}})
    if page["path"] != "/":
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"}]
        if page["path"].startswith("/guides/") and page["path"] != "/guides/":
            crumbs.append({"@type": "ListItem", "position": 2, "name": "Guides", "item": base + "/guides/"})
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1,
                       "name": page["crumb"], "item": base + page["path"]})
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if not graph:
        return ""
    payload = {"@context": "https://schema.org", "@graph": graph}
    return f'<script type="application/ld+json">{json.dumps(payload, ensure_ascii=False)}</script>'


def build_page(page: dict, origin: str | None, adsense_id: str | None, version: str) -> str:
    path = page["path"]
    robots = "index,follow,max-image-preview:large" if origin else "noindex,nofollow"
    canonical = f'<link rel="canonical" href="{origin}{path}">' if origin else ""
    og_url = f'<meta property="og:url" content="{origin}{path}">' if origin else ""
    og_image = f"{origin}/assets/og.svg" if origin else "/assets/og.svg"
    ads_script = ""
    if adsense_id:
        ads_script = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
                      f'?client={esc(adsense_id)}" crossorigin="anonymous"></script>')
    if page["kind"] == "home":
        body = f'<main id="main">{home_body(adsense_id)}</main>'
    else:
        if path.startswith("/guides/") and path != "/guides/":
            crumb = (f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a>'
                     f'<span aria-hidden="true">/</span><a href="/guides/">Guides</a>'
                     f'<span aria-hidden="true">/</span><span aria-current="page">{esc(page["crumb"])}</span></nav>')
        else:
            crumb = (f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a>'
                     f'<span aria-hidden="true">/</span><span aria-current="page">{esc(page["crumb"])}</span></nav>')
        body = (f'<main id="main"><section class="page-heading"><div class="page-heading-inner">{crumb}'
                f'<p class="eyebrow">{esc(page["eyebrow"])}</p><h1>{esc(page["h1"])}</h1>'
                f'<p class="page-intro">{esc(page["intro"])}</p></div></section>{page["body"]}</main>')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>(function(){{try{{var t=localStorage.getItem('ww-theme');if(t)document.documentElement.dataset.theme=t;else if(matchMedia('(prefers-color-scheme: dark)').matches)document.documentElement.dataset.theme='dark';}}catch(e){{}}}})();</script>
<meta name="theme-color" content="#0f766e">
<meta name="robots" content="{robots}">
<title>{esc(page["title"])}</title>
<meta name="description" content="{esc(page["description"])}">
{canonical}
<meta property="og:type" content="{"article" if page.get("guide") else "website"}">
<meta property="og:site_name" content="WorkWorth">
<meta property="og:title" content="{esc(page["title"])}">
<meta property="og:description" content="{esc(page["description"])}">
<meta property="og:image" content="{og_image}">
{og_url}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page["title"])}">
<meta name="twitter:description" content="{esc(page["description"])}">
<meta name="twitter:image" content="{og_image}">
<link rel="icon" href="/assets/mark.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css?v={version}">
{json_ld(page, origin)}
{ads_script}
</head>
<body data-page="{esc(page["kind"])}">
{header(page["path"])}
{body}
{footer()}
<noscript><p class="noscript-note">WorkWorth's calculators need JavaScript — the math runs in your browser, so there is no server version. The guides and explanations above still work.</p></noscript>
<script type="module" src="/assets/js/app.mjs?v={version}"></script>
</body>
</html>
'''


def collect_pages(adsense_id) -> list[dict]:
    pages = [{
        "path": "/", "slug": "", "kind": "home", "crumb": "Home",
        "title": "WorkWorth — Freelance Pricing Calculators & Tools",
        "description": "Free freelance calculators for hourly rates, project pricing, platform fees, quotes, invoices and retainers. No account; your numbers stay in your browser.",
        "eyebrow": "", "h1": "Know your worth. Price your work.", "intro": "", "body": "",
    }, {
        "path": "/tools/", "slug": "tools", "kind": "tools", "crumb": "Tools",
        "title": "All Freelance Calculators & Tools | WorkWorth",
        "description": f"All {len(TOOLS)} WorkWorth tools in one place: rates, project pricing, fees, quotes, invoices, retainers, billable hours and tax set-aside.",
        "eyebrow": "The toolkit", "h1": "Every tool, one page",
        "intro": "Search or filter by category. Each tool shows its formula, a worked example and the assumptions behind the result.",
        "body": f'<section class="section-section"><div class="section-kicker"><span>Directory</span></div><div>{directory(TOOLS)}</div></section>',
    }, {
        "path": "/guides/", "slug": "guides", "kind": "guides", "crumb": "Guides",
        "title": "Freelance Pricing Guides | WorkWorth",
        "description": "Plain-spoken guides to freelance pricing: hourly rates, fixed prices, retainers, platform fees, quotes vs invoices, and raising your rates.",
        "eyebrow": "Guides", "h1": "Pricing, explained plainly",
        "intro": "The reasoning behind the calculators, with worked numbers you can check.",
        "body": guides_index_body(),
    }]
    for tool in TOOLS:
        pages.append({
            "path": f'/{tool["slug"]}/', "slug": tool["slug"], "kind": tool["kind"],
            "crumb": tool["name"], "title": tool["title"], "description": tool["description"],
            "eyebrow": tool["category"], "h1": tool["h1"], "intro": tool["intro"],
            "body": tool_body(tool, adsense_id), "tool": tool, "faqs": tool["faqs"],
        })
    for guide in GUIDES:
        pages.append({
            "path": f'/guides/{guide["slug"]}/', "slug": f'guides/{guide["slug"]}',
            "kind": "guide", "crumb": guide["h1"], "title": guide["title"],
            "description": guide["description"], "eyebrow": "Guide",
            "h1": guide["h1"], "intro": guide["intro"],
            "body": guide_body(guide, adsense_id), "guide": guide, "faqs": guide["faq"],
        })
    info = [
        ("about", "About WorkWorth — Transparent Freelance Pricing",
         "Why WorkWorth shows its formulas, who builds it, and what the calculators deliberately do not do.",
         "About", "About WorkWorth", "A small toolkit with a simple rule: show the working."),
        ("privacy", "Privacy | WorkWorth",
         "How WorkWorth handles your numbers: browser-first calculations, local storage you control, and honest notes on hosting and future advertising.",
         "Privacy", "Privacy", "Your numbers stay in your browser. Here is the detail."),
        ("terms", "Terms & Disclaimer | WorkWorth",
         "WorkWorth estimates are planning tools, not tax, legal or financial advice. Fee presets, trademarks and availability, in plain language.",
         "Terms", "Terms & disclaimer", "Short, plain, and worth reading once."),
        ("cookies", "Cookies & Local Storage | WorkWorth",
         "WorkWorth sets no tracking cookies. The three functional local-storage items it uses, listed in full.",
         "Cookies", "Cookies & local storage", "No tracking. Three functional items, listed in full."),
        ("contact", "Contact | WorkWorth",
         "Report a bug, a wrong fee rate or a feature idea through the public GitHub issue tracker — the channel that actually gets answered.",
         "Contact", "Contact", "The channel that gets answered, and why there is no form."),
    ]
    for slug, title, description, eyebrow, h1, intro in info:
        pages.append({
            "path": f"/{slug}/", "slug": slug, "kind": slug, "crumb": h1,
            "title": title, "description": description, "eyebrow": eyebrow,
            "h1": h1, "intro": intro, "body": info_body(slug, adsense_id),
        })
    return pages


def validate_site_url(value: str | None) -> str | None:
    if not value:
        return None
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if (parsed.scheme != "https" or not host or parsed.path not in ("", "/")
            or parsed.query or parsed.fragment or parsed.username or parsed.password):
        raise SystemExit("--site-url must be a bare HTTPS origin, e.g. https://workworth.example.com")
    if host in ("localhost", "example.com", "example.org") or host.endswith((".example", ".example.com", ".example.org", ".example.net", ".test", ".invalid", ".local")):
        raise SystemExit(f"--site-url host '{host}' is not a real production origin; refusing to make the site indexable under it.")
    return f"https://{parsed.netloc.lower()}"


def validate_adsense_id(value: str | None) -> str | None:
    if not value:
        return None
    if not re.fullmatch(r"ca-pub-\d{10,20}", value):
        raise SystemExit("--adsense-id must look like ca-pub-1234567890123456")
    return value


def write_auxiliary(pages, origin, adsense_id, version):
    manifest = {
        "name": "WorkWorth — Freelance Pricing Tools",
        "short_name": "WorkWorth",
        "description": "Free freelance pricing calculators that run in your browser.",
        "start_url": "/", "scope": "/", "display": "standalone",
        "background_color": "#faf7f1", "theme_color": "#0f766e",
        "icons": [{"src": "/assets/mark.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
    }
    (PUBLIC / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    cache_urls = ["/", "/tools/", "/guides/"] + [f'/{t["slug"]}/' for t in TOOLS]
    cache_urls += [f"/assets/css/site.css?v={version}", f"/assets/js/app.mjs?v={version}",
                   "/assets/js/calculators.mjs", "/assets/mark.svg", "/manifest.webmanifest"]
    sw = f"""/* WorkWorth offline cache. Bump comes from the asset version hash. */
const CACHE = "workworth-{version}";
const CORE = {json.dumps(cache_urls)};
self.addEventListener("install", (event) => {{
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(CORE)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", (event) => {{
  event.waitUntil(caches.keys().then((keys) => Promise.all(
    keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))
  )).then(() => self.clients.claim()));
}});
self.addEventListener("fetch", (event) => {{
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  event.respondWith(
    fetch(event.request).then((response) => {{
      const copy = response.clone();
      caches.open(CACHE).then((cache) => cache.put(event.request, copy));
      return response;
    }}).catch(() => caches.match(event.request).then((hit) => hit || caches.match("/")))
  );
}});
"""
    (PUBLIC / "sw.js").write_text(sw, encoding="utf-8")

    headers = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/assets/*
  Cache-Control: public, max-age=31536000, immutable

/sw.js
  Cache-Control: no-cache
"""
    (PUBLIC / "_headers").write_text(headers, encoding="utf-8")

    redirects = """/hourly-rate /hourly-rate-calculator/ 301
/quote /freelance-quote-generator/ 301
/invoice /freelance-invoice-generator/ 301
/retainer /monthly-retainer-calculator/ 301
/upwork-fees /upwork-fee-calculator/ 301
"""
    (PUBLIC / "_redirects").write_text(redirects, encoding="utf-8")

    robots = "User-agent: *\nAllow: /\n"
    if origin:
        def priority(path):
            if path == "/":
                return "1.0"
            if path in ("/tools/", "/guides/"):
                return "0.9"
            if path.startswith("/guides/"):
                return "0.7"
            if path in ("/about/", "/contact/"):
                return "0.5"
            if path in ("/privacy/", "/terms/", "/cookies/"):
                return "0.3"
            return "0.8"
        urls = "\n".join(
            f"  <url><loc>{origin}{p['path']}</loc><lastmod>{TODAY.isoformat()}</lastmod>"
            f"<priority>{priority(p['path'])}</priority></url>" for p in pages
        )
        sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                   '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                   f"{urls}\n</urlset>\n")
        (PUBLIC / "sitemap.xml").write_text(sitemap, encoding="utf-8")
        robots += f"Sitemap: {origin}/sitemap.xml\n"
    else:
        (PUBLIC / "sitemap.xml").unlink(missing_ok=True)
    (PUBLIC / "robots.txt").write_text(robots, encoding="utf-8")

    if adsense_id:
        publisher = adsense_id.removeprefix("ca-")
        (PUBLIC / "ads.txt").write_text(
            f"google.com, {publisher}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    else:
        (PUBLIC / "ads.txt").unlink(missing_ok=True)

    (PUBLIC / "manus-routes.json").unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-url", help="Verified public HTTPS origin; omit before launch.")
    parser.add_argument("--adsense-id", help="AdSense publisher id, e.g. ca-pub-1234567890123456.")
    args = parser.parse_args()
    origin = validate_site_url(args.site_url)
    adsense_id = validate_adsense_id(args.adsense_id)
    version = asset_version()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    pages = collect_pages(adsense_id)
    for page in pages:
        target = PUBLIC / page["slug"] / "index.html" if page["slug"] else PUBLIC / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(build_page(page, origin, adsense_id, version), encoding="utf-8")

    tool_suggestions = "".join(
        f'<li><a href="/{t["slug"]}/">{esc(t["name"])}</a></li>' for t in TOOLS[:5])
    not_found_page = {
        "path": "/404.html", "slug": "404", "kind": "404", "crumb": "Not found",
        "title": "Page not found | WorkWorth",
        "description": "That page is not here — it may have moved. Try one of the WorkWorth freelance calculators or guides instead.",
        "eyebrow": "404", "h1": "This page is not here",
        "intro": "The address may have changed, or the link may be incomplete.",
        "body": (f'<section class="section-section"><div class="section-kicker"><span>Popular tools</span></div>'
                 f'<div class="prose"><ul>{tool_suggestions}</ul>'
                 f'<p><a class="button button-primary" href="/">Back to WorkWorth</a></p></div></section>'),
    }
    html_404 = build_page(not_found_page, None, None, version)
    (PUBLIC / "404.html").write_text(html_404, encoding="utf-8")

    write_auxiliary(pages, origin, adsense_id, version)
    print(f"Generated {len(pages)} pages + 404 in {PUBLIC} (asset version {version}).")
    print("SEO mode: production origin configured." if origin
          else "SEO mode: preview/noindex; pass --site-url with the real origin at launch.")
    print("Ads: AdSense slots + ads.txt emitted." if adsense_id
          else "Ads: off. Pass --adsense-id ca-pub-... once approved.")


if __name__ == "__main__":
    main()
