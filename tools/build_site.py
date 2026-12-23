#!/usr/bin/env python3
"""Generate WorkWorth's content-bearing static pages with no third-party dependencies."""
from __future__ import annotations
import argparse
from html import escape
from pathlib import Path
from urllib.parse import urlparse
import json

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
CHECKED_DATE = "2026-12-23"

PAGES = [
    {"path": "/", "slug": "", "title": "WorkWorth | Know Your Worth. Price Your Work.", "description": "Build a freelance rate from your income target, price projects transparently, estimate take-home pay, and prepare clear client quotes.", "keywords": "freelance pricing, hourly rate calculator, project pricing, freelance income", "eyebrow": "A clearer way to price independent work", "h1": "Know your worth. Price your work.", "intro": "Start with the income you want to keep. Work through the time, fees, and costs behind it. Leave with a number you can explain.", "kind": "home"},
    {"path": "/hourly-rate-calculator/", "slug": "hourly-rate-calculator", "title": "Freelance Hourly Rate Calculator | WorkWorth", "description": "Estimate a sustainable freelance hourly rate from take-home goals, expenses, working time, billable capacity, and an optional tax assumption.", "keywords": "freelance hourly rate, billable hours, income goal, hourly pricing", "eyebrow": "Rate planning · 01", "h1": "Build an hourly rate around the income you want to keep.", "intro": "Turn an annual take-home goal into a rate by making expenses, estimated tax, time off, and billable hours visible.", "kind": "hourly", "formula": "Required annual revenue = annual expenses + take-home target ÷ (1 − estimated tax rate). Hourly rate = required revenue ÷ annual billable hours.", "explanation": "This simplified model applies the tax estimate to profit after expenses. It is a planning estimate, not a country-specific tax calculation. Change each assumption to see how your rate moves.", "example": "Illustrative case: a $60,000 take-home goal, $12,000 annual expenses, a 20% tax estimate, 48 working weeks, five days per week, and six billable hours per day produce 1,440 annual billable hours and an estimated rate of $60.42."},
    {"path": "/freelance-project-pricing-calculator/", "slug": "freelance-project-pricing-calculator", "title": "Freelance Project Pricing Calculator | WorkWorth", "description": "Price a freelance project with a visible breakdown for labor, revision hours, contingency, rush work, and additional expenses.", "keywords": "freelance project pricing, project quote calculator, revision estimate, rush fee", "eyebrow": "Project pricing · 02", "h1": "Price the work, including the parts clients do not see.", "intro": "Build a project estimate from effort, revisions, uncertainty, timing, and out-of-pocket costs—without hiding the math.", "kind": "project", "formula": "Labor = (base hours + included revision hours) × hourly rate. Adjusted labor = labor × (1 + contingency) × (1 + rush rate). Estimate = adjusted labor + expenses.", "explanation": "Enter revision hours only when they are not already included in the base estimate. Contingency and rush adjustments apply to labor, not expenses.", "example": "Illustrative case: 20 base hours plus four revision hours at $80/hour, 10% contingency, 15% rush adjustment, and $120 in expenses produce an estimated quote of $2,548.80."},
    {"path": "/freelance-income-calculator/", "slug": "freelance-income-calculator", "title": "Freelance Income Calculator | Fees, Tax & Take-Home", "description": "See freelance revenue after platform and processing fees, business expenses, estimated tax, and any operating loss.", "keywords": "freelance income calculator, platform fees, take home pay, freelance expenses", "eyebrow": "Income planning · 03", "h1": "See what remains after the business costs.", "intro": "Separate revenue, fees, expenses, estimated tax, and take-home pay. If costs exceed revenue, the estimate shows the loss instead of hiding it.", "kind": "income", "formula": "Net before tax = gross revenue − fees − expenses. Taxable profit = max(0, net before tax). Operating loss = max(0, −net before tax). Take-home = net before tax − estimated tax.", "explanation": "The tax estimate applies only to positive net results. Actual deductible costs, tax bases, and tax rates depend on your location and circumstances.", "example": "Illustrative case: $10,000 revenue, $800 platform fees, $2,700 expenses, and a 20% estimate leave $6,500 before tax, $1,300 estimated tax, and $5,200 take-home."},
    {"path": "/upwork-fee-calculator/", "slug": "upwork-fee-calculator", "title": "Upwork Fee Calculator | WorkWorth", "description": "Estimate the fee on an Upwork contract using the exact rate shown for that contract; the official fee can vary from 0% to 15%.", "keywords": "Upwork fee calculator, freelancer service fee, contract fee, Upwork rate", "eyebrow": "Platform fees · 04", "h1": "Use the rate on your contract, not a guess.", "intro": "Upwork's freelancer service fee varies by contract. Enter the exact percentage shown with your offer or contract to estimate the fee and amount after it.", "kind": "fee", "formula": "Estimated fee = gross amount × your contract fee rate + any fixed amount you enter. Amount after fee = gross amount − estimated fee.", "explanation": "Upwork states that its Freelancer Service Fee ranges from 0% to 15% per contract, is shown before the contract begins, and is fixed once the contract starts. Exceptions and contract terms can apply. This tool does not determine the rate for your contract.", "example": "Illustrative only: if a $1,000 amount has a user-entered 10% fee, the estimated fee is $100 and the amount after that fee is $900. This example is not a default or a claim about your contract.", "source": "https://support.upwork.com/hc/en-us/articles/211062538-Learn-about-the-Freelancer-Service-Fee"},
    {"path": "/freelance-quote-generator/", "slug": "freelance-quote-generator", "title": "Freelance Quote Generator | Printable Client Quotes", "description": "Create a clear freelance quote with itemized work, quantities, prices, dates, currency, and payment terms—then print or save it as PDF.", "keywords": "freelance quote generator, client quote, printable estimate, service proposal", "eyebrow": "Client-ready documents · 05", "h1": "Put a clear price in a client-ready quote.", "intro": "Add the scope, line items, dates, and terms. Preview the document, then use your browser's print dialog to print or save it as a PDF.", "kind": "quote", "formula": "Each line total = quantity × unit price. Quote total = the sum of all line totals.", "explanation": "WorkWorth does not send quote details to a server or save them automatically. Keep the page open while editing; printing or saving a PDF is handled by your browser.", "example": "Use the example button to preview a clearly labeled sample quote. Replace all sample names and amounts before sharing a real document."},
    {"path": "/monthly-retainer-calculator/", "slug": "monthly-retainer-calculator", "title": "Freelance Retainer Calculator | WorkWorth", "description": "Estimate a monthly freelance retainer and compare its effective rate against included capacity and expected monthly hours.", "keywords": "freelance retainer calculator, monthly retainer, included hours, effective hourly rate", "eyebrow": "Recurring work · 06", "h1": "Make recurring work add up month after month.", "intro": "Estimate a monthly retainer from included hours or equivalent deliverable effort, then compare the rate with the capacity you reserve and expect to use.", "kind": "retainer", "formula": "Baseline = included hours × hourly equivalent rate. Monthly estimate = baseline × (1 + premium − discount). Effective rate = monthly estimate ÷ included or expected hours.", "explanation": "Reserved capacity is shown separately and is not added to included hours. Use equivalent hours when pricing a deliverable-based package.", "example": "Illustrative case: 20 included hours at $100/hour with a 10% discount gives $1,800 per month, an effective $90 per included hour, or $100 per expected hour when 18 hours are used."},
    {"path": "/about/", "slug": "about", "title": "About WorkWorth | Transparent Freelance Pricing", "description": "Why WorkWorth makes freelance pricing assumptions visible and keeps practical calculators simple, private, and editable.", "keywords": "about WorkWorth, freelance pricing tools, transparent calculations, independent work", "eyebrow": "About WorkWorth", "h1": "Clear numbers make better conversations.", "intro": "WorkWorth is a small set of practical tools for independent professionals who want to understand the assumptions behind a price.", "kind": "about"},
    {"path": "/privacy/", "slug": "privacy", "title": "WorkWorth Privacy | Browser-First Calculators", "description": "How WorkWorth handles calculator assumptions and quote details, including what stays in your browser and what the hosting platform may process.", "keywords": "WorkWorth privacy, browser calculator privacy, quote data, freelance tools", "eyebrow": "Privacy", "h1": "Your numbers stay in your browser.", "intro": "The calculators run on this page. Quote details are not submitted to a WorkWorth server or saved automatically.", "kind": "privacy"},
    {"path": "/contact/", "slug": "contact", "title": "Contact WorkWorth | Contact Information", "description": "Contact information for WorkWorth. A direct support channel has not been configured for this MVP.", "keywords": "contact WorkWorth, WorkWorth support", "eyebrow": "Contact", "h1": "A contact channel is not set up yet.", "intro": "We do not publish an email address or form until a real, monitored channel is available.", "kind": "contact"},
]

CURRENCIES = [("USD", "USD — US dollar"), ("CAD", "CAD — Canadian dollar"), ("GBP", "GBP — British pound"), ("EUR", "EUR — euro"), ("AUD", "AUD — Australian dollar"), ("NZD", "NZD — New Zealand dollar"), ("INR", "INR — Indian rupee"), ("JPY", "JPY — Japanese yen")]

FIELD_GROUPS = {
    "hourly": [
        ("Rate assumptions", [
            ("currency", "Currency", "select", "Format only; no currency conversion is performed.", None, None, None, True),
            ("takeHome", "Desired annual take-home", "number", "Enter the personal income you want after the estimated tax.", "0.01", "0", None, True),
            ("expenses", "Annual business expenses", "number", "Estimated costs paid by the business over one year.", "0.01", "0", None, True),
            ("taxRate", "Estimated tax rate (%)", "number", "Optional planning estimate. Leave at 0 if you do not want a tax estimate.", "0.01", "0", "99.99", False),
        ]),
        ("Working capacity", [
            ("workingWeeks", "Working weeks per year", "number", "Enter weeks after holidays and other time off.", "1", "1", "52", True),
            ("daysPerWeek", "Working days per week", "number", "Typical range: 1 to 7.", "1", "1", "7", True),
            ("billableHoursPerDay", "Billable hours per working day", "number", "Count only hours you expect to bill to clients.", "0.25", "0.25", "24", True),
        ]),
    ],
    "project": [
        ("Project estimate", [
            ("currency", "Currency", "select", "Formatting only; no currency conversion.", None, None, None, True),
            ("baseHours", "Base work hours", "number", "Project effort before any separate revision hours.", "0.25", "0", None, True),
            ("revisionHours", "Included revision hours", "number", "Only add revision effort not already counted in base hours.", "0.25", "0", None, False),
            ("hourlyRate", "Hourly rate", "number", "Use your own rate or the result from the hourly rate tool.", "0.01", "0", None, True),
            ("contingencyRate", "Complexity / contingency (%)", "number", "An optional allowance applied to labor only.", "0.1", "0", "100", False),
            ("rushRate", "Rush adjustment (%)", "number", "An optional timing adjustment applied to labor only.", "0.1", "0", "100", False),
            ("expenses", "Additional expenses", "number", "Travel, materials, or other project costs added after labor adjustments.", "0.01", "0", None, False),
        ]),
    ],
    "income": [
        ("Income assumptions", [
            ("currency", "Currency", "select", "Formatting only; no currency conversion.", None, None, None, True),
            ("grossRevenue", "Gross revenue", "number", "Revenue before the listed fees and expenses.", "0.01", "0", None, True),
            ("platformRate", "Platform fee (%)", "number", "Enter the effective rate that applies to you, or leave at 0.", "0.01", "0", "100", False),
            ("platformFixed", "Platform fee amount", "number", "An optional fixed charge in the selected currency.", "0.01", "0", None, False),
            ("processingRate", "Payment processing fee (%)", "number", "Enter an effective rate, or leave at 0.", "0.01", "0", "100", False),
            ("processingFixed", "Payment processing fee amount", "number", "An optional fixed charge in the selected currency.", "0.01", "0", None, False),
            ("expenses", "Business expenses", "number", "Costs for the same period as gross revenue.", "0.01", "0", None, True),
            ("taxRate", "Estimated tax rate (%)", "number", "Applied only to a positive estimated result before tax.", "0.01", "0", "99.99", False),
        ]),
    ],
    "fee": [
        ("Contract assumptions", [
            ("currency", "Currency", "select", "Formatting only; no currency conversion.", None, None, None, True),
            ("grossAmount", "Gross contract amount", "number", "Enter the amount to which the fee applies.", "0.01", "0", None, True),
            ("feeRate", "Exact fee rate shown for this contract (%)", "number", "Enter the exact rate displayed in your offer or contract (official published range: 0%–15%). No default rate is assumed.", "0.01", "0", "15", True),
            ("fixedFee", "Additional fixed fee (optional)", "number", "Use only if a separate fixed fee applies.", "0.01", "0", None, False),
        ]),
    ],
    "retainer": [
        ("Monthly capacity", [
            ("currency", "Currency", "select", "Formatting only; no currency conversion.", None, None, None, True),
            ("includedHours", "Included monthly hours", "number", "For deliverables, enter the equivalent effort in hours.", "0.25", "0.25", None, True),
            ("hourlyRate", "Hourly-equivalent rate", "number", "The baseline rate for included work.", "0.01", "0", None, True),
            ("expectedHours", "Expected hours used per month", "number", "Optional; used to show an additional effective rate.", "0.25", "0", None, False),
            ("reservedHours", "Capacity reserved for this client", "number", "Displayed as context; not added to included hours.", "0.25", "0", None, False),
            ("discountRate", "Discount (%)", "number", "Optional discount from the baseline monthly amount.", "0.01", "0", "99.99", False),
            ("premiumRate", "Premium (%)", "number", "Optional premium applied to the same baseline.", "0.01", "0", None, False),
        ]),
    ],
}

EXAMPLES = {
    "hourly": {"currency": "USD", "takeHome": "60000", "expenses": "12000", "taxRate": "20", "workingWeeks": "48", "daysPerWeek": "5", "billableHoursPerDay": "6"},
    "project": {"currency": "USD", "baseHours": "20", "revisionHours": "4", "hourlyRate": "80", "contingencyRate": "10", "rushRate": "15", "expenses": "120"},
    "income": {"currency": "USD", "grossRevenue": "10000", "platformRate": "8", "platformFixed": "0", "processingRate": "0", "processingFixed": "0", "expenses": "2700", "taxRate": "20"},
    "fee": {"currency": "USD", "grossAmount": "1000", "feeRate": "10", "fixedFee": "0"},
    "retainer": {"currency": "USD", "includedHours": "20", "hourlyRate": "100", "expectedHours": "18", "reservedHours": "22", "discountRate": "10", "premiumRate": "0"},
    "quote": {"currency": "USD", "freelancerName": "Studio Example", "clientName": "Client Example", "projectName": "Brand identity concept", "projectDescription": "Illustrative scope only — replace before sharing.", "quoteDate": "2026-12-23", "expirationDate": "2027-01-22", "paymentTerms": "50% to begin; balance on delivery.", "notes": "Sample quote. Replace all details before sending.", "items": [{"description": "Identity design", "quantity": "1", "unitPrice": "750"}, {"description": "Brand guide", "quantity": "1", "unitPrice": "350"}]},
}

RELATED = {
    "hourly": ["freelance-project-pricing-calculator", "freelance-income-calculator", "monthly-retainer-calculator"],
    "project": ["hourly-rate-calculator", "freelance-quote-generator", "monthly-retainer-calculator"],
    "income": ["hourly-rate-calculator", "upwork-fee-calculator", "freelance-project-pricing-calculator"],
    "fee": ["freelance-income-calculator", "hourly-rate-calculator", "freelance-project-pricing-calculator"],
    "quote": ["freelance-project-pricing-calculator", "hourly-rate-calculator", "monthly-retainer-calculator"],
    "retainer": ["hourly-rate-calculator", "freelance-project-pricing-calculator", "freelance-quote-generator"],
}


def esc(value: str) -> str:
    return escape(value, quote=True)


def field_html(kind: str, field: tuple) -> str:
    name, label, input_type, help_text, step, minimum, maximum, required = field
    ident = f"{kind}-{name}"
    described = f"{ident}-help {ident}-error"
    req = " required" if required else ""
    if input_type == "select":
        options = "".join(f'<option value="{code}">{esc(text)}</option>' for code, text in CURRENCIES)
        control = f'<select id="{ident}" name="{name}" data-field="{name}" aria-describedby="{described}"{req}>{options}</select>'
    else:
        attrs = f' step="{step}"' if step else ""
        attrs += f' min="{minimum}"' if minimum is not None else ""
        attrs += f' max="{maximum}"' if maximum is not None else ""
        control = f'<input id="{ident}" name="{name}" data-field="{name}" type="number" inputmode="decimal"{attrs} aria-describedby="{described}" aria-invalid="false"{req}>'
    return f'''<div class="field">
      <label for="{ident}">{esc(label)}{' <span class="required-mark" aria-hidden="true">*</span>' if required else ''}</label>
      {control}
      <p class="field-help" id="{ident}-help">{esc(help_text)}</p>
      <p class="field-error" id="{ident}-error" hidden></p>
    </div>'''


def form_html(kind: str) -> str:
    if kind == "quote":
        return '''<form class="calculator-form quote-form" data-calculator="quote" novalidate>
      <fieldset><legend>Quote details</legend><div class="field-grid">
        <div class="field"><label for="quote-freelancer">Your name or business <span class="required-mark" aria-hidden="true">*</span></label><input id="quote-freelancer" name="freelancerName" data-field="freelancerName" required aria-describedby="quote-freelancer-help quote-freelancer-error"><p id="quote-freelancer-help" class="field-help">Shown as the sender on the quote.</p><p id="quote-freelancer-error" class="field-error" hidden></p></div>
        <div class="field"><label for="quote-client">Client name <span class="required-mark" aria-hidden="true">*</span></label><input id="quote-client" name="clientName" data-field="clientName" required aria-describedby="quote-client-help quote-client-error"><p id="quote-client-help" class="field-help">The person or organization receiving the quote.</p><p id="quote-client-error" class="field-error" hidden></p></div>
        <div class="field"><label for="quote-project">Project title <span class="required-mark" aria-hidden="true">*</span></label><input id="quote-project" name="projectName" data-field="projectName" required aria-describedby="quote-project-help quote-project-error"><p id="quote-project-help" class="field-help">A short name for the work.</p><p id="quote-project-error" class="field-error" hidden></p></div>
        <div class="field"><label for="quote-currency">Currency</label><select id="quote-currency" name="currency" data-field="currency">''' + "".join(f'<option value="{code}">{esc(text)}</option>' for code, text in CURRENCIES) + '''</select><p class="field-help">Formatting only; no currency conversion.</p></div>
        <div class="field field-wide"><label for="quote-description">Project description</label><textarea id="quote-description" name="projectDescription" data-field="projectDescription" rows="3" aria-describedby="quote-description-help"></textarea><p id="quote-description-help" class="field-help">Keep scope and exclusions clear.</p></div>
        <div class="field"><label for="quote-date">Quote date <span class="required-mark" aria-hidden="true">*</span></label><input id="quote-date" name="quoteDate" data-field="quoteDate" type="date" required aria-describedby="quote-date-error"><p id="quote-date-error" class="field-error" hidden></p></div>
        <div class="field"><label for="quote-expiration">Expiration date <span class="required-mark" aria-hidden="true">*</span></label><input id="quote-expiration" name="expirationDate" data-field="expirationDate" type="date" required aria-describedby="quote-expiration-error"><p id="quote-expiration-error" class="field-error" hidden></p></div>
      </div></fieldset>
      <fieldset><legend>Line items</legend><p class="field-help">Add the work or deliverables and their price. Totals are recalculated in this browser.</p><div class="line-items" data-line-items><div class="line-item" data-line-item><div class="field"><label for="line-description-1">Description</label><input id="line-description-1" data-line-description required></div><div class="field"><label for="line-quantity-1">Quantity</label><input id="line-quantity-1" data-line-quantity type="number" min="0.01" step="0.01" inputmode="decimal" value="1" required></div><div class="field"><label for="line-price-1">Unit price</label><input id="line-price-1" data-line-price type="number" min="0" step="0.01" inputmode="decimal" required></div><button class="remove-line" type="button" data-remove-line aria-label="Remove line item 1">Remove</button></div></div><button class="button button-secondary" type="button" data-add-line>Add a line item</button></fieldset>
      <fieldset><legend>Optional terms</legend><div class="field-grid"><div class="field"><label for="quote-terms">Payment terms</label><textarea id="quote-terms" name="paymentTerms" data-field="paymentTerms" rows="2"></textarea><p class="field-help">Use terms you have agreed with the client.</p></div><div class="field"><label for="quote-notes">Additional notes</label><textarea id="quote-notes" name="notes" data-field="notes" rows="2"></textarea><p class="field-help">Optional details or exclusions.</p></div></div></fieldset>
      <div class="form-actions"><button class="button button-primary" type="submit">Update quote preview</button><button class="button button-secondary" type="button" data-load-example>Load example</button><button class="text-button" type="reset">Clear quote</button></div><p class="sample-status" data-sample-status role="status" aria-live="polite"></p><p class="privacy-note">Quote information stays in this browser session. It is not sent to a WorkWorth server.</p>
    </form>'''
    groups = FIELD_GROUPS[kind]
    group_markup = "".join(f'<fieldset><legend>{esc(legend)}</legend><div class="field-grid">' + "".join(field_html(kind, field) for field in fields) + "</div></fieldset>" for legend, fields in groups)
    return f'''<form class="calculator-form" data-calculator="{kind}" novalidate>
      {group_markup}
      <div class="form-actions"><button class="button button-primary" type="submit">Calculate estimate</button><button class="button button-secondary" type="button" data-load-example>Load example</button><button class="text-button" type="reset">Clear inputs</button></div>
      <p class="sample-status" data-sample-status role="status" aria-live="polite"></p>
    </form>'''


def header() -> str:
    links = [("Tools", "/#tools"), ("About", "/about/"), ("Privacy", "/privacy/"), ("Contact", "/contact/")]
    nav = "".join(f'<a href="{path}">{label}</a>' for label, path in links)
    return f'''<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><div class="header-inner"><a class="wordmark" href="/" aria-label="WorkWorth home"><span class="wordmark-mark" aria-hidden="true">W</span><span>WorkWorth</span></a><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav"><span>Menu</span><svg aria-hidden="true" viewBox="0 0 20 20"><path d="M3 5h14M3 10h14M3 15h14"/></svg></button><nav id="primary-nav" class="primary-nav" aria-label="Main navigation">{nav}<a class="nav-cta" href="/hourly-rate-calculator/">Start with your rate</a></nav></div></header>'''


def footer() -> str:
    links = "".join(
        f'<a href="{p["path"]}">{esc(p["h1"])}</a>'
        for p in PAGES
        if p["kind"] not in ("home", "about", "privacy", "contact")
    )
    return f'''<footer class="site-footer"><div class="footer-main"><div class="footer-brand"><a class="wordmark" href="/"><span class="wordmark-mark" aria-hidden="true">W</span><span>WorkWorth</span></a><p>Know Your Worth. Price Your Work.</p><p class="footer-note">Planning estimates, not tax or legal advice.</p></div><div class="footer-tools"><h2>Tools</h2><nav aria-label="Calculator tools">{links}</nav></div><div class="footer-about"><h2>About</h2><a href="/about/">About WorkWorth</a><a href="/privacy/">Privacy</a><a href="/contact/">Contact</a></div></div><div class="footer-bottom"><span>© {CHECKED_DATE[:4]} WorkWorth</span><span>Clear assumptions. Better estimates.</span></div></footer><script type="module" src="/assets/js/app.mjs"></script>'''


def home_body() -> str:
    return '''<section class="hero home-hero"><div class="hero-copy"><p class="eyebrow">A clearer way to price independent work</p><h1>Know your worth.<br><span>Price your work.</span></h1><p class="hero-intro">Start with the income you want to keep. Work through the time, fees, and costs behind it. Leave with a number you can explain.</p><div class="hero-actions"><a class="button button-primary" href="/hourly-rate-calculator/">Calculate my hourly rate</a><a class="text-link" href="#tools">Explore the six tools</a></div><p class="micro-trust">No account required. Calculator inputs stay in this browser.</p></div><aside class="rate-note" data-sample="true" aria-label="Illustrative hourly rate example"><div class="note-top"><span class="note-label">Illustrative scenario</span><span class="note-index">01 / RATE</span></div><p class="note-target">Annual take-home target <strong>$60,000</strong></p><div class="note-rule" aria-hidden="true"><span></span></div><dl class="note-math"><div><dt>Billable hours / year</dt><dd>1,440</dd></div><div><dt>Required revenue</dt><dd>$87,000</dd></div></dl><div class="note-result"><span>Starting rate</span><strong>$60.42<span>/hr</span></strong></div><p class="note-caption">Sample values only · Change every assumption</p></aside></section>
    <section class="section-section intro-band"><div class="section-kicker"><span>01</span><span>Start with the math</span></div><div><h2>A price is a set of choices, not a mystery.</h2><p>WorkWorth shows how time, expenses, platform charges, and estimated taxes shape a price. Change an assumption and see what moves.</p></div></section>
    <section id="tools" class="section-section tool-index"><div class="section-kicker"><span>02</span><span>Choose a starting point</span></div><div class="tool-index-content"><header class="section-heading"><h2>Six tools for the work behind your work.</h2><p>Use one calculator on its own, or follow the links to move from an income goal to a client-ready estimate.</p></header><div class="tool-feature-row"><a class="tool-feature" href="/hourly-rate-calculator/"><span class="tool-number">01 / RATE</span><h3>Set an hourly target</h3><p>Translate take-home goals, expenses, time off, and billable hours into a starting rate.</p><span class="tool-link">Open rate calculator <span aria-hidden="true">→</span></span></a><a class="tool-feature" href="/freelance-project-pricing-calculator/"><span class="tool-number">02 / PROJECT</span><h3>Price a project</h3><p>Account for labor, revisions, contingency, rush work, and additional expenses.</p><span class="tool-link">Build a project estimate <span aria-hidden="true">→</span></span></a></div><div class="tool-list"><a href="/freelance-income-calculator/"><span class="tool-number">03</span><span><strong>Estimate take-home income</strong><small>See fees, expenses, estimated tax, and operating loss.</small></span><span class="tool-arrow" aria-hidden="true">→</span></a><a href="/upwork-fee-calculator/"><span class="tool-number">04</span><span><strong>Check an Upwork fee</strong><small>Use the exact rate on your contract, never a guessed default.</small></span><span class="tool-arrow" aria-hidden="true">→</span></a><a href="/freelance-quote-generator/"><span class="tool-number">05</span><span><strong>Prepare a client quote</strong><small>Itemize work and print or save the quote as a PDF.</small></span><span class="tool-arrow" aria-hidden="true">→</span></a><a href="/monthly-retainer-calculator/"><span class="tool-number">06</span><span><strong>Plan a monthly retainer</strong><small>Compare the monthly price with included and expected hours.</small></span><span class="tool-arrow" aria-hidden="true">→</span></a></div></div></section>
    <section class="section-section method-strip"><div class="section-kicker"><span>03</span><span>Made to be adjusted</span></div><div class="method-cards"><article class="method-card method-card-large"><span class="method-mark">A</span><h2>Every assumption is visible.</h2><p>See what the estimate includes, what it leaves out, and how to change it for your situation.</p></article><article class="method-card"><span class="method-mark">B</span><h2>Your information stays local.</h2><p>Calculations run in the page. Quote details are not sent to a WorkWorth server.</p></article><article class="method-card"><span class="method-mark">C</span><h2>No single price fits everyone.</h2><p>Use the result as a planning point—not a promise about what a client will pay.</p></article></div></section>
    <section class="closing-cta"><p class="eyebrow">Make your next number make sense</p><h2>Build your rate from the life you want to fund.</h2><a class="button button-light" href="/hourly-rate-calculator/">Start with the hourly rate tool</a></section>'''


def info_body(page: dict) -> str:
    if page["kind"] == "about":
        return '''<div class="info-layout"><aside class="info-aside"><span class="aside-number">01</span><p>Plain language. Visible formulas. Editable assumptions.</p></aside><div class="prose"><section><h2>Why WorkWorth exists</h2><p>Freelance prices are shaped by more than the hours spent on a task. Time off, non-billable work, fees, expenses, revisions, and capacity all affect what a sustainable rate looks like.</p><p>WorkWorth brings those moving parts into one place. Each tool shows its assumptions so you can adjust the estimate rather than accept a number without context.</p></section><section><h2>What the tools do—and do not do</h2><p>They provide deterministic planning estimates. They do not convert currencies, determine market rates, calculate local tax obligations, or guarantee that a client will accept a quote.</p><p>For platform charges, use the rate that applies to your actual contract. WorkWorth only shows a published range when an official source verifies it.</p></section><section><h2>Built for independent work</h2><p>There are no accounts or saved quote records in this MVP. Use the tools in your browser, then decide what to print or share.</p><p><a href="/privacy/">Read the privacy details</a> or start with the <a href="/hourly-rate-calculator/">hourly rate calculator</a>.</p></section></div></div>'''
    if page["kind"] == "contact":
        return '''<div class="info-layout"><aside class="info-aside"><span class="aside-number">01</span><p>Real contact details, only when there is a monitored destination.</p></aside><div class="prose"><section><h2>No monitored support channel is available</h2><p>This MVP has no configured support email or message endpoint. We have not added a placeholder address or a form that cannot deliver messages.</p></section><section><h2>Keep private information private</h2><p>Do not include client names, payment details, account credentials, or other sensitive information in public feedback. Calculator inputs and quote details are processed in your browser and are not sent to a WorkWorth contact service.</p></section><section><h2>Product information</h2><p>For how this site handles data, read the <a href="/privacy/">privacy page</a>. For the project background, visit <a href="/about/">About WorkWorth</a>.</p></section></div></div>'''
    return '''<div class="info-layout"><aside class="info-aside"><span class="aside-number">01</span><p>Browser-first calculations. No quote submission form.</p></aside><div class="prose"><section><h2>What WorkWorth processes</h2><p>Calculator formulas run in your browser. WorkWorth does not send the values you enter to a WorkWorth application server. Quote details remain in the current page session and are not saved automatically. If you print or save as PDF, your browser handles that action.</p></section><section><h2>What is not saved by the app</h2><p>This MVP has no user accounts, database, quote history, or local-storage saving. Refreshing or closing the page may remove unsaved inputs.</p></section><section><h2>Hosting and platform data</h2><p>The current preview is hosted through Manus. The platform may process technical request logs or service metrics. The project’s injected site analytics are disabled, but WorkWorth cannot control all platform or CDN telemetry. The preview may also display platform branding and its related scripts.</p><p>The production hosting provider, if changed later, may have its own logs and privacy terms. This page must be reviewed against the actual hosting configuration before a public launch.</p></section><section><h2>External services</h2><p>WorkWorth adds no analytics SDK, advertising pixel, font request, or calculator-data API. The Upwork page links to Upwork’s official help content; opening that link takes you to Upwork.</p></section><section><h2>Contact</h2><p>No public contact channel has been provided for this MVP, so WorkWorth does not display a made-up email address or a form that cannot send messages.</p></section></div></div>'''


def tool_body(page: dict) -> str:
    kind = page["kind"]
    quote = kind == "quote"
    faqs = {
        "hourly": [("How are billable hours estimated?", "Annual billable hours are working weeks × working days per week × billable hours per day. Enter working weeks after holidays and time off, and count only client-billable hours."), ("Does this calculate my actual taxes?", "No. The optional percentage is a simplified planning assumption applied to target income after expenses; local tax rules may differ." )],
        "project": [("Are revision rounds included automatically?", "No. Enter only revision hours not already counted in base work hours, to avoid double counting."), ("What do contingency and rush adjustments affect?", "Both adjustments apply to labor in sequence. Additional expenses are added afterward without either adjustment." )],
        "income": [("How is estimated tax handled when costs exceed revenue?", "The estimate applies tax only to positive net results. It shows an operating loss separately rather than treating the loss as zero take-home."), ("Does this determine deductible expenses?", "No. Enter your own expense estimate; deductibility and tax treatment depend on your location and circumstances." )],
        "fee": [("What rate should I enter?", "Use the exact Freelancer Service Fee shown for your contract. The published 0%–15% range is not a prediction of your individual rate."), ("Can WorkWorth determine my Upwork fee?", "No. Upwork says the rate is shown before a contract begins and fixed once it starts; exceptions and contract terms may apply." )],
        "quote": [("Where are quote details stored?", "The quote is assembled in this browser page and is not submitted to a WorkWorth server or saved automatically by the app."), ("How do I save a PDF?", "Choose Print or save as PDF and use the save-to-PDF option in your browser's print dialog." )],
        "retainer": [("Is reserved capacity added to included hours?", "No. Reserved hours are displayed separately as capacity context; they are not added to the included workload."), ("Why show an effective rate for expected hours?", "It lets you compare the monthly estimate with the hours you expect to use, separately from the hours included in the agreement." )],
    }
    faq_html = "".join(f'<details><summary>{esc(question)}</summary><p>{esc(answer)}</p></details>' for question, answer in faqs[kind])
    result_markup = '''<div class="result-empty" data-result-empty><span class="empty-rule" aria-hidden="true"></span><p>Enter your assumptions or load the labeled example to see the breakdown.</p></div><div class="result-error" data-result-error role="alert" hidden></div><div class="result-content" data-result-content role="status" aria-live="polite" hidden><p class="result-overline" data-result-overline></p><p class="result-primary" data-result-primary></p><p class="result-subtitle" data-result-subtitle></p><dl class="result-details" data-result-details></dl><p class="result-footnote" data-result-footnote></p><button class="button button-secondary copy-button" type="button" data-copy-result>Copy breakdown</button><p class="copy-status" data-copy-status role="status" aria-live="polite"></p></div>'''
    if quote:
        result_markup = '''<div class="result-empty" data-result-empty><span class="empty-rule" aria-hidden="true"></span><p>Complete the required quote details to preview the document.</p></div><div class="result-error" data-result-error role="alert" hidden></div><div class="quote-preview" data-quote-preview hidden><div class="quote-paper"><div class="quote-paper-top"><span class="quote-paper-brand">WorkWorth / Quote</span><span data-preview-date></span></div><h3 data-preview-project></h3><p class="quote-description" data-preview-description></p><div class="quote-parties"><div><span>Prepared by</span><strong data-preview-freelancer></strong></div><div><span>Prepared for</span><strong data-preview-client></strong></div></div><div class="quote-table-wrap"><table class="quote-table"><thead><tr><th>Item</th><th>Qty</th><th>Unit price</th><th>Total</th></tr></thead><tbody data-preview-items></tbody><tfoot><tr><th colspan="3">Total</th><td data-preview-total></td></tr></tfoot></table></div><div class="quote-terms"><p><strong>Valid through:</strong> <span data-preview-expiration></span></p><p><strong>Payment terms:</strong> <span data-preview-terms></span></p><p><strong>Notes:</strong> <span data-preview-notes></span></p></div><p class="quote-private-note">Prepared in your browser. WorkWorth does not store or send this quote.</p></div><div class="quote-actions"><button class="button button-primary" type="button" data-print-quote>Print or save as PDF</button><button class="button button-secondary" type="button" data-copy-result>Copy quote summary</button></div><p class="copy-status" data-copy-status role="status" aria-live="polite"></p></div>'''
    source_note = ""
    if page.get("source"):
        source_note = f'''<aside class="source-note"><span class="source-label">Official source · checked {CHECKED_DATE}</span><p>Upwork says the Freelancer Service Fee ranges from 0% to 15% per contract. The exact rate is shown before a contract begins and is fixed once it starts. Exceptions apply. WorkWorth does not choose a rate for you.</p><a href="{page['source']}" target="_blank" rel="noopener noreferrer">Read Upwork’s fee explanation <span aria-hidden="true">↗</span></a></aside>'''
    return f'''<section class="calculator-section" aria-label="Interactive {esc(page['h1'])}"><div class="tool-layout"><div class="tool-input-column"><div class="tool-panel-top"><div><span class="panel-index">WORKSHEET / {kind.upper()}</span><h2>Your assumptions</h2></div><span class="panel-state">Calculated in this browser</span></div>{source_note}{form_html(kind)}</div><section class="result-panel" aria-labelledby="result-heading"><div class="result-panel-top"><div><span class="panel-index">OUTPUT / BREAKDOWN</span><h2 id="result-heading">Your estimate</h2></div><span class="result-mark" aria-hidden="true">W.</span></div>{result_markup}</section></div></section><section class="method-section"><div class="section-kicker"><span>HOW IT WORKS</span><span>Assumptions matter</span></div><div class="method-copy"><div><h2>Show the working, not just the answer.</h2><p>{esc(page['explanation'])}</p></div><div class="formula-block"><span class="formula-label">Calculation</span><p>{esc(page['formula'])}</p></div><div class="example-block"><span class="formula-label">Worked example · illustrative</span><p>{esc(page['example'])}</p></div></div></section><section class="faq-section"><div class="section-kicker"><span>FAQ</span><span>Practical answers</span></div><div class="faq-list">{faq_html}</div></section><section class="related-section"><div class="section-kicker"><span>KEEP GOING</span><span>Related tools</span></div><div class="related-links">{related_links(kind)}</div></section>'''


def related_links(kind: str) -> str:
    by_slug = {p["slug"]: p for p in PAGES}
    items = []
    for slug in RELATED.get(kind, []):
        p = by_slug[slug]
        items.append(f'<a href="{p["path"]}"><span class="related-kicker">{esc(p["eyebrow"])}</span><strong>{esc(p["h1"])}</strong><span class="tool-arrow" aria-hidden="true">→</span></a>')
    return "".join(items)


def build_page(page: dict, site_url: str | None) -> str:
    path = page["path"]
    title = esc(page["title"])
    description = esc(page["description"])
    kws = esc(page["keywords"])
    robots = "index,follow" if site_url else "noindex,nofollow"
    canonical = f'<link rel="canonical" href="{site_url}{path}">' if site_url else ""
    og_url = f'<meta property="og:url" content="{site_url}{path}">' if site_url else ""
    main = home_body() if page["kind"] == "home" else info_body(page) if page["kind"] in ("about", "privacy", "contact") else tool_body(page)
    if page["kind"] == "home":
        body = f'''<main id="main">{main}</main>'''
    else:
        breadcrumb = f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{esc(page["eyebrow"])}</span></nav>'
        body = f'''<main id="main"><section class="page-heading"><div class="page-heading-inner">{breadcrumb}<p class="eyebrow">{esc(page['eyebrow'])}</p><h1>{esc(page['h1'])}</h1><p class="page-intro">{esc(page['intro'])}</p></div></section>{main}</main>'''
    source_comment = f"<!-- Fee source checked: {CHECKED_DATE}; rate must be entered from the user's contract. -->" if page.get("source") else ""
    page_html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f8fafc">
  <meta name="robots" content="{robots}">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta name="keywords" content="{kws}">
  {canonical}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="WorkWorth">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  {og_url}
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <link rel="icon" href="/assets/mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/assets/css/site.css">
  {source_comment}
</head>
<body data-page="{esc(page['kind'])}">
{header()}
{body}
{footer()}
</body>
</html>
'''
    return "\n".join(line.rstrip() for line in page_html.splitlines()) + "\n"


def validate_site_url(value: str | None) -> str | None:
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path not in ("", "/") or parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise SystemExit("--site-url must be a real HTTPS origin only, e.g. https://workworth.example")
    return f"https://{parsed.netloc.lower()}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-url", help="Verified public HTTPS origin; omit before public launch.")
    args = parser.parse_args()
    origin = validate_site_url(args.site_url)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        target = PUBLIC / page["slug"] / "index.html" if page["slug"] else PUBLIC / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(build_page(page, origin), encoding="utf-8")
    not_found = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Page not found | WorkWorth</title><link rel="stylesheet" href="/assets/css/site.css"></head><body>{header()}<main id="main" class="page-heading"><div class="page-heading-inner"><p class="eyebrow">404 · PAGE NOT FOUND</p><h1>This page is not here.</h1><p class="page-intro">The address may have changed, or the link may be incomplete. Return to WorkWorth or choose one of the calculators.</p><p><a class="button button-primary" href="/">Back to WorkWorth</a></p></div></main>{footer()}</body></html>'''
    (PUBLIC / "404.html").write_text(not_found, encoding="utf-8")
    routes = {"routes": [{"path": p["path"].rstrip("/") or "/", "title": p["title"].split(" | ")[0]} for p in PAGES]}
    (PUBLIC / "manus-routes.json").write_text(json.dumps(routes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    robots = "User-agent: *\nAllow: /\n"
    if origin:
        urls = "\n".join(f"  <url><loc>{origin}{p['path']}</loc></url>" for p in PAGES)
        sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'
        (PUBLIC / "sitemap.xml").write_text(sitemap, encoding="utf-8")
        robots += f"Sitemap: {origin}/sitemap.xml\n"
    else:
        (PUBLIC / "sitemap.xml").unlink(missing_ok=True)
    (PUBLIC / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"Generated {len(PAGES)} static pages in {PUBLIC}.")
    print("SEO mode: production origin configured." if origin else "SEO mode: preview/noindex; no canonical or sitemap emitted until a verified origin is supplied.")

if __name__ == "__main__":
    main()
