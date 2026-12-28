// WorkWorth front end. Everything runs locally: no accounts, no uploads.
// Saved scenarios, theme and your rate live in this browser's local storage.
import {
  calculateHourlyRate, calculateProjectPrice, calculateIncome, calculatePlatformFee,
  calculateRetainer, calculateQuote, grossUpFee, comparePlatformFees, calculateDayRate,
  calculateRateRaise, calculateTaxSetAside, calculateLateFee, calculateBillableHours,
} from "./calculators.mjs";

const $ = (root, selector) => root.querySelector(selector);
const $$ = (root, selector) => [...root.querySelectorAll(selector)];
const touched = new WeakSet();

const EXAMPLES = {
  hourly: { currency: "USD", takeHome: "60000", expenses: "12000", benefits: "6000", taxRate: "20", profitMarginRate: "5", workingWeeks: "48", daysPerWeek: "5", billableHoursPerDay: "6" },
  project: { currency: "USD", baseHours: "20", revisionHours: "4", hourlyRate: "80", contingencyRate: "10", rushRate: "15", expenses: "120", discountRate: "0", taxRate: "0", depositRate: "50" },
  income: { currency: "USD", grossRevenue: "10000", platformRate: "8", platformFixed: "0", processingRate: "2.9", processingFixed: "30", expenses: "2700", taxRate: "20" },
  fee: { currency: "USD", grossAmount: "1000", feeRate: "10", fixedFee: "0", desiredNet: "1000" },
  platformfee: { currency: "USD", amount: "1000", fiverrRate: "20", stripeRate: "2.9", stripeFixed: "0.30", paypalRate: "2.99", paypalFixed: "0", upworkRate: "10", directRate: "0" },
  retainer: { currency: "USD", includedHours: "20", hourlyRate: "100", expectedHours: "18", reservedHours: "22", discountRate: "10", premiumRate: "0", overageHours: "3", overageRate: "125" },
  dayrate: { currency: "USD", hourlyRate: "75", hoursPerDay: "6", daysPerWeek: "5", workingWeeks: "46", utilizationRate: "70" },
  rateraise: { currency: "USD", currentRate: "80", increaseRate: "10", targetRate: "", hoursPerMonth: "80", clientName: "Alex", effectiveDate: "1 February 2027" },
  taxsetaside: { currency: "USD", paymentAmount: "4000", paymentsPerMonth: "2", taxRate: "25", expenseRate: "10" },
  latefee: { currency: "USD", invoiceAmount: "2500", monthlyRate: "1.5", daysLate: "30", graceDays: "0", flatFee: "0", clientName: "Alex", invoiceRef: "invoice 2026-014" },
  billable: { currency: "USD", hourlyRate: "90", roundingMinutes: "15",
    entries: [
      { description: "Client project work", hours: "18.4", billable: true },
      { description: "Revision round", hours: "5.6", billable: true },
      { description: "Admin and invoicing", hours: "6", billable: false },
      { description: "Marketing", hours: "4", billable: false },
    ] },
  quote: { currency: "USD", freelancerName: "Studio Example", clientName: "Client Example",
    projectName: "Brand identity concept", docNumber: "Q-2026-014",
    projectDescription: "Illustrative scope only — replace before sharing.",
    discountRate: "0", taxRate: "0", paymentTerms: "50% to begin; balance on delivery.",
    notes: "Sample quote. Replace all details before sending.",
    items: [{ description: "Identity design", quantity: "1", unitPrice: "750" },
            { description: "Brand guide", quantity: "1", unitPrice: "350" }] },
  invoice: { currency: "USD", freelancerName: "Studio Example", clientName: "Client Example",
    projectName: "Brand identity concept", docNumber: "2026-014",
    projectDescription: "Illustrative invoice only — replace before sending.",
    discountRate: "0", taxRate: "10", amountPaid: "500",
    paymentTerms: "Balance due within 14 days of the invoice date.",
    notes: "Sample invoice. Replace all details before sending.",
    items: [{ description: "Identity design", quantity: "1", unitPrice: "750" },
            { description: "Brand guide", quantity: "1", unitPrice: "350" }] },
};

// ---------- formatting ----------
const LOCALES = { INR: "en-IN", JPY: "ja-JP", KRW: "ko-KR", VND: "vi-VN", IDR: "id-ID",
  BRL: "pt-BR", PLN: "pl-PL", TRY: "tr-TR", AED: "en-AE", SAR: "en-SA" };
function money(value, currency = "USD") {
  try {
    return new Intl.NumberFormat(LOCALES[currency] || "en-US",
      { style: "currency", currency }).format(value);
  } catch {
    return `${currency} ${Number(value).toFixed(2)}`;
  }
}
function number(value, maximumFractionDigits = 2) {
  return new Intl.NumberFormat("en-US", { maximumFractionDigits }).format(value);
}
function textDate(value) {
  if (!value) return "—";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("en-US", { year: "numeric", month: "short", day: "numeric" }).format(date);
}
function isoDate(offsetDays = 0) {
  const d = new Date(); d.setDate(d.getDate() + offsetDays);
  return d.toISOString().slice(0, 10);
}

// ---------- site chrome: theme, menu, embed, service worker ----------
const themeToggle = $(document, "[data-theme-toggle]");
function syncThemeToggle() {
  const dark = document.documentElement.dataset.theme === "dark";
  themeToggle?.setAttribute("aria-pressed", String(dark));
  themeToggle?.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
}
themeToggle?.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("ww-theme", next); } catch { /* private mode */ }
  syncThemeToggle();
});
syncThemeToggle();

const menuButton = $(document, ".menu-toggle");
const primaryNav = $(document, "#primary-nav");
menuButton?.addEventListener("click", () => {
  const open = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!open));
  primaryNav?.classList.toggle("is-open", !open);
});
primaryNav?.addEventListener("click", (event) => {
  if (event.target.closest("a")) {
    menuButton?.setAttribute("aria-expanded", "false");
    primaryNav.classList.remove("is-open");
  }
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menuButton?.getAttribute("aria-expanded") === "true") {
    menuButton.setAttribute("aria-expanded", "false");
    primaryNav?.classList.remove("is-open");
    menuButton.focus();
  }
});

if (new URLSearchParams(location.search).get("embed") === "1") {
  document.body.classList.add("embed");
}
if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
  navigator.serviceWorker.register("/sw.js").catch(() => { /* offline is a bonus */ });
}

// ---------- home: mini calculator + directory filter ----------
const miniInputs = $$(document, "[data-mini]");
function runMini() {
  const takeHome = Number($(document, '[data-mini="takeHome"]')?.value || 0);
  const hours = Number($(document, '[data-mini="hours"]')?.value || 0);
  const label = $(document, "[data-mini-hours-label]");
  const result = $(document, "[data-mini-result]");
  if (label) label.textContent = String(hours);
  if (result && hours > 0) {
    const rate = takeHome / (hours * 48);
    result.replaceChildren(document.createTextNode(money(rate)));
    const span = document.createElement("span"); span.textContent = "/hr";
    result.append(span);
  }
}
miniInputs.forEach((input) => input.addEventListener("input", runMini));
runMini();

for (const directory of $$(document, "[data-directory]")) {
  const search = $(directory, "[data-tool-search]");
  const chips = $$(directory, "[data-filter]");
  const cards = $$(directory, "[data-tool-card]");
  const empty = $(directory, "[data-directory-empty]");
  let category = "All";
  const apply = () => {
    const query = (search?.value || "").trim().toLowerCase();
    let visible = 0;
    for (const card of cards) {
      const match = (category === "All" || card.dataset.category === category)
        && (!query || card.dataset.search.includes(query));
      card.hidden = !match;
      if (match) visible += 1;
    }
    if (empty) empty.hidden = visible > 0;
  };
  search?.addEventListener("input", apply);
  chips.forEach((chip) => chip.addEventListener("click", () => {
    category = chip.dataset.filter;
    chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    apply();
  }));
}

// ---------- validation ----------
function errorElement(input) {
  let error = input.id ? document.getElementById(`${input.id}-error`) : null;
  if (!error) {
    error = document.createElement("p");
    error.id = `${input.id || input.name}-error`;
    error.className = "field-error";
    error.hidden = true;
    input.insertAdjacentElement("afterend", error);
    const described = input.getAttribute("aria-describedby");
    input.setAttribute("aria-describedby", [described, error.id].filter(Boolean).join(" "));
  }
  return error;
}
function setFieldError(input, message, visible) {
  const error = errorElement(input);
  const show = Boolean(visible && message);
  error.textContent = show ? message : "";
  error.hidden = !show;
  input.setAttribute("aria-invalid", show ? "true" : "false");
}
function validateFields(form) {
  const errors = [];
  const values = {};
  for (const input of $$(form, "[data-field]")) {
    const raw = input.value;
    let message = "";
    if (input.required && String(raw).trim() === "") {
      message = "Complete this field to calculate an estimate.";
    } else if (input.type === "number" && String(raw).trim() !== "") {
      const parsed = Number(raw);
      if (!Number.isFinite(parsed)) message = "Enter a valid number.";
      else if (input.min !== "" && parsed < Number(input.min)) message = `Enter at least ${input.min}.`;
      else if (input.max !== "" && parsed > Number(input.max)) message = `Enter no more than ${input.max}.`;
      values[input.name] = parsed;
    } else if (input.type === "number") {
      values[input.name] = input.name === "desiredNet" || input.name === "targetRate"
        || input.name === "expectedHours" || input.name === "reservedHours"
        || input.name === "overageRate" ? "" : 0;
    } else {
      values[input.name] = String(raw).trim();
    }
    const show = Boolean(form.dataset.attempted === "true" || touched.has(input));
    setFieldError(input, message, show);
    if (message) errors.push({ input, message });
  }
  return { values, errors };
}

// ---------- result panel ----------
function panel() { return $(document, ".result-panel"); }
function setEmpty(show = true) {
  const p = panel(); if (!p) return;
  const empty = $(p, "[data-result-empty]"); if (empty) empty.hidden = !show;
  const error = $(p, "[data-result-error]"); if (error) error.hidden = true;
  const content = $(p, "[data-result-content]"); if (content) content.hidden = true;
  const preview = $(p, "[data-quote-preview]"); if (preview) preview.hidden = true;
  delete p.dataset.copyText; delete p.dataset.csvText; delete p.dataset.scriptText;
}
function showPanelError(message) {
  const p = panel(); if (!p) return;
  const empty = $(p, "[data-result-empty]"); if (empty) empty.hidden = true;
  const content = $(p, "[data-result-content]"); if (content) content.hidden = true;
  const preview = $(p, "[data-quote-preview]"); if (preview) preview.hidden = true;
  const error = $(p, "[data-result-error]");
  if (error) { error.textContent = message; error.hidden = false; }
  delete p.dataset.copyText; delete p.dataset.csvText; delete p.dataset.scriptText;
}
let announceTimer = null;
function announce(text) {
  const region = $(document, "[data-result-announcer]");
  if (!region) return;
  clearTimeout(announceTimer);
  announceTimer = setTimeout(() => { region.textContent = text; }, 600);
}
function renderResult(view) {
  const p = panel();
  const content = $(p, "[data-result-content]");
  $(p, "[data-result-empty]").hidden = true;
  $(p, "[data-result-error]").hidden = true;
  content.hidden = false;
  $(content, "[data-result-overline]").textContent = view.overline;
  $(content, "[data-result-primary]").textContent = view.primary;
  $(content, "[data-result-subtitle]").textContent = view.subtitle;
  $(content, "[data-result-footnote]").textContent = view.footnote || "";
  const dl = $(content, "[data-result-details]");
  dl.replaceChildren();
  for (const [label, value] of view.details) {
    const dt = document.createElement("dt"); dt.textContent = label;
    const dd = document.createElement("dd"); dd.textContent = value;
    dl.append(dt, dd);
  }
  const scriptBlock = $(content, "[data-script-block]");
  if (view.script) {
    scriptBlock.hidden = false;
    $(scriptBlock, "[data-script-title]").textContent = view.scriptTitle || "Copy-ready script";
    $(scriptBlock, "[data-script-text]").textContent = view.script;
    p.dataset.scriptText = view.script;
  } else {
    scriptBlock.hidden = true;
    delete p.dataset.scriptText;
  }
  p.dataset.copyText = view.copyText;
  p.dataset.csvText = view.details.map(([l, v]) => `"${l.replaceAll('"', '""')}","${String(v).replaceAll('"', '""')}"`).join("\n");
  announce(`${view.overline}: ${view.primary}`);
}

// ---------- calculator views ----------
function viewFor(kind, v) {
  const c = v.currency || "USD";
  const m = (x) => money(x, c);
  if (kind === "hourly") {
    const r = calculateHourlyRate(v);
    try { localStorage.setItem("ww-rate", JSON.stringify({ rate: Math.round(r.suggestedHourlyRate * 100) / 100, currency: c })); } catch { /* ignore */ }
    const fewer = calculateHourlyRate({ ...v, billableHoursPerDay: v.billableHoursPerDay * 0.8 });
    return { overline: "Hourly rate / estimate", primary: `${m(r.suggestedHourlyRate)} / hour`,
      subtitle: "A starting rate built from your income target and billable capacity. Saved on this device so other tools can prefill it.",
      details: [["Annual billable hours", `${number(r.annualBillableHours)} hours`],
        ["Take-home target", m(v.takeHome)], ["Business expenses", m(v.expenses)],
        ["Benefits cost", m(r.benefits)], ["Tax gross-up", m(r.incomeGrossUp)],
        ["Required annual revenue", m(r.requiredAnnualRevenue)],
        ["Day rate at this pace", m(r.dayRate)],
        ["If billable time drops 20%", `${m(fewer.suggestedHourlyRate)} / hour`]],
      footnote: "Simplified planning estimate. Tax treatment varies by location; the sensitivity row shows why honest billable hours matter.",
      copyText: `WorkWorth hourly rate estimate\nRate: ${m(r.suggestedHourlyRate)} / hour\nAnnual billable hours: ${number(r.annualBillableHours)}\nRequired annual revenue: ${m(r.requiredAnnualRevenue)}\nTake-home target: ${m(v.takeHome)}\nExpenses: ${m(v.expenses)}` };
  }
  if (kind === "project") {
    const r = calculateProjectPrice(v);
    return { overline: "Project estimate", primary: m(r.estimatedQuote),
      subtitle: "Labor adjustments, expenses, discount and tax kept separate — with the deposit split below.",
      details: [["Base + revision hours", `${number(v.baseHours + v.revisionHours)} hours`],
        ["Labor subtotal", m(r.laborSubtotal)],
        ["Contingency + rush adjustment", m(r.contingencyAmount)],
        ["Additional expenses", m(r.additionalExpenses)],
        ["Discount", `−${m(r.discountAmount)}`], ["Tax / VAT", m(r.taxAmount)],
        ["Estimated quote", m(r.estimatedQuote)],
        ["Deposit to start", m(r.depositAmount)], ["Balance on delivery", m(r.balanceDue)],
        ["Effective hourly rate", `${m(r.effectiveHourlyRate)} / hour`]],
      footnote: "Check the effective rate: it is what this fixed price really pays per hour.",
      copyText: `WorkWorth project estimate\nEstimated quote: ${m(r.estimatedQuote)}\nDeposit: ${m(r.depositAmount)}\nBalance: ${m(r.balanceDue)}\nEffective rate: ${m(r.effectiveHourlyRate)} / hour` };
  }
  if (kind === "income") {
    const r = calculateIncome(v);
    const loss = r.estimatedOperatingLoss > 0;
    return { overline: loss ? "Net result / loss" : "Net result / estimate",
      primary: loss ? `${m(r.estimatedOperatingLoss)} operating loss` : `${m(r.estimatedTakeHome)} take-home`,
      subtitle: loss ? "Fees and expenses exceed revenue in this estimate." : "After the fees, expenses and estimated tax entered.",
      details: [["Gross revenue", m(r.grossRevenue)], ["Platform fee", m(r.platformFee)],
        ["Processing fee", m(r.processingFee)], ["Business expenses", m(r.businessExpenses)],
        ["Net before tax", m(r.netResultBeforeTax)], ["Taxable profit", m(r.estimatedTaxableProfit)],
        ["Operating loss", m(r.estimatedOperatingLoss)], ["Estimated tax", m(r.estimatedTax)],
        ["Estimated take-home", m(r.estimatedTakeHome)]],
      footnote: "Simplified estimate. Deductible costs and tax rules vary by location.",
      copyText: `WorkWorth income estimate\nGross: ${m(r.grossRevenue)}\nFees: ${m(r.fees)}\nExpenses: ${m(r.businessExpenses)}\nEstimated tax: ${m(r.estimatedTax)}\nTake-home: ${m(r.estimatedTakeHome)}` };
  }
  if (kind === "fee") {
    const r = calculatePlatformFee(v);
    const details = [["Gross amount", m(r.grossAmount)], ["Fee rate entered", `${number(r.feeRate)}%`],
      ["Fixed fee", m(r.fixedFee)], ["Estimated fee", m(r.feeAmount)], ["Amount after fee", m(r.amountAfterFee)]];
    if (v.desiredNet !== "" && Number(v.desiredNet) > 0) {
      const g = grossUpFee({ desiredNet: v.desiredNet, feeRate: v.feeRate, fixedFee: v.fixedFee });
      details.push(["To keep " + m(g.desiredNet) + ", charge", m(g.chargeAmount)],
        ["Fee inside that price", m(g.feeAmount)]);
    }
    return { overline: "Contract fee / your rate", primary: m(r.feeAmount),
      subtitle: `Estimated fee at ${number(r.feeRate)}%${r.fixedFee ? ` plus ${m(r.fixedFee)} fixed` : ""}.`,
      details, footnote: "Enter the exact rate shown for your contract. The published 0–15% range is not a quote for your contract.",
      copyText: `WorkWorth Upwork fee estimate\nGross: ${m(r.grossAmount)}\nRate entered: ${number(r.feeRate)}%\nFee: ${m(r.feeAmount)}\nAfter fee: ${m(r.amountAfterFee)}` };
  }
  if (kind === "platformfee") {
    const r = comparePlatformFees({ amount: v.amount, channels: [
      { name: "Fiverr", rate: v.fiverrRate, fixed: 0 },
      { name: "Stripe", rate: v.stripeRate, fixed: v.stripeFixed },
      { name: "PayPal", rate: v.paypalRate, fixed: v.paypalFixed },
      { name: "Upwork", rate: v.upworkRate, fixed: 0 },
      { name: "Direct", rate: v.directRate, fixed: 0 },
    ] });
    return { overline: "Channel comparison", primary: `${r.cheapestName} keeps the most`,
      subtitle: `On ${m(r.amount)}, the lowest fee is ${m(r.cheapestFee)} via ${r.cheapestName}. The dearest channel is buying you clients, not just processing.`,
      details: r.rows.map((row) => [`${row.name} (${number(row.rate)}%${row.fixed ? ` + ${m(row.fixed)}` : ""})`,
        `fee ${m(row.fee)} · net ${m(row.net)}`]),
      footnote: "Presets checked against official pricing pages; your account may differ. Edit any rate that has changed.",
      copyText: `WorkWorth platform fee comparison on ${m(r.amount)}\n` +
        r.rows.map((row) => `${row.name}: fee ${m(row.fee)}, net ${m(row.net)}`).join("\n") };
  }
  if (kind === "retainer") {
    const r = calculateRetainer(v);
    const details = [["Baseline monthly amount", m(r.baseline)],
      ["Included hours", `${number(r.includedHours)} hours`],
      ["Effective rate / included hour", `${m(r.effectiveRateByIncludedHours)} / hour`]];
    if (r.expectedHours) details.push(["Expected hours", `${number(r.expectedHours)} hours`],
      ["Effective rate / expected hour", `${m(r.effectiveRateByExpectedHours)} / hour`]);
    if (r.reservedHours !== null) details.push(["Capacity reserved", `${number(r.reservedHours)} hours (separate)`]);
    details.push(["Discount", `${number(r.discountRate)}%`], ["Premium", `${number(r.premiumRate)}%`],
      ["Annual contract value", m(r.annualValue)]);
    if (r.overageHours > 0) details.push(["Overage", `${number(r.overageHours)} h × ${m(r.overageRate)} = ${m(r.overageAmount)}`],
      ["Total with overage", m(r.totalWithOverage)]);
    return { overline: "Monthly retainer / estimate", primary: `${m(r.monthlyEstimate)} / month`,
      subtitle: "Capacity, adjustments and overage shown separately, so the agreement can be too.",
      details, footnote: "Reserved capacity is not extra included work — it is time kept free, and part of what the client pays for.",
      copyText: `WorkWorth retainer estimate\nMonthly: ${m(r.monthlyEstimate)}\nEffective per included hour: ${m(r.effectiveRateByIncludedHours)}\nAnnual value: ${m(r.annualValue)}` };
  }
  if (kind === "dayrate") {
    const r = calculateDayRate(v);
    return { overline: "Day rate / conversion", primary: `${m(r.dayRate)} / day`,
      subtitle: "At your stated billable hours per day — before expenses and tax.",
      details: [["Day rate", m(r.dayRate)], ["Weekly rate", m(r.weeklyRate)],
        ["Monthly average at " + number(r.utilizationRate) + "% sold", m(r.monthlyAverage)], ["Monthly if every day sold", m(r.monthlyAtFullCapacity)], ["Annual gross (fully sold)", m(r.annualGross)],
        ["Annual at " + number(r.utilizationRate) + "% utilization", m(r.annualAtUtilization)],
        ["Billable hours per year", `${number(r.annualBillableHours)} hours`]],
      footnote: "Utilization is the honest input: unsold days are why day rates look richer than they are.",
      copyText: `WorkWorth day rate\nDay: ${m(r.dayRate)}\nWeek: ${m(r.weeklyRate)}\nAnnual at ${number(r.utilizationRate)}% utilization: ${m(r.annualAtUtilization)}` };
  }
  if (kind === "rateraise") {
    const r = calculateRateRaise(v);
    const name = v.clientName || "there";
    const when = v.effectiveDate || "the start of next month";
    const script = `Hi ${name},\n\nA quick note on pricing: from ${when}, my hourly rate moves from ${m(r.currentRate)} to ${m(r.newRate)}. Work already quoted stays at the agreed price.\n\nThe change reflects current demand and the experience I bring to the work. I value working with you and wanted to give you proper notice rather than spring it on an invoice.\n\nHappy to talk through scope or scheduling if that helps.\n\nBest regards`;
    return { overline: "Rate raise / impact", primary: `${m(r.newRate)} / hour`,
      subtitle: `Up ${m(r.difference)} (${number(r.increasePercent)}%) from ${m(r.currentRate)}.`,
      details: [["Current rate", `${m(r.currentRate)} / hour`], ["New rate", `${m(r.newRate)} / hour`],
        ["Increase", `${number(r.increasePercent)}%`],
        ["Extra per month", m(r.extraPerMonth)], ["Extra per year", m(r.extraPerYear)],
        ["Work you could lose and still break even", number(r.maxWorkLossRate) + "%"]],
      footnote: "Give notice, honour quoted work, and keep the explanation short. Script below.",
      script, scriptTitle: "Email script — edit before sending",
      copyText: `WorkWorth rate raise\n${m(r.currentRate)} → ${m(r.newRate)} / hour (+${number(r.increasePercent)}%)\nExtra per year: ${m(r.extraPerYear)}` };
  }
  if (kind === "taxsetaside") {
    const r = calculateTaxSetAside(v);
    return { overline: "Set aside / per payment", primary: m(r.setAsidePerPayment),
      subtitle: `Move this to a separate account the day each ${m(v.paymentAmount)} payment lands.`,
      details: [["Tax reserve per payment", m(r.setAsidePerPayment)],
        ["Expense reserve per payment", m(r.expenseReservePerPayment)],
        ["Genuinely spendable", m(r.spendablePerPayment)],
        ["Tax pot per month", m(r.setAsidePerMonth)],
        ["Tax pot per quarter", m(r.setAsidePerQuarter)],
        ["Tax pot per year", m(r.setAsidePerYear)]],
      footnote: "A cash-flow habit, not a tax calculation. Confirm your percentage with an accountant for your country.",
      copyText: `WorkWorth tax set-aside\nPer payment: ${m(r.setAsidePerPayment)}\nPer quarter: ${m(r.setAsidePerQuarter)}\nSpendable per payment: ${m(r.spendablePerPayment)}` };
  }
  if (kind === "latefee") {
    const r = calculateLateFee(v);
    const name = v.clientName || "there";
    const ref = v.invoiceRef || "the outstanding invoice";
    const script = r.chargeableDays <= 14
      ? `Hi ${name},\n\nJust a friendly nudge on ${ref} for ${m(r.invoiceAmount)}, which was due recently. It may simply be stuck in process — could you check on your side?\n\nHappy to resend the invoice if useful.\n\nThanks very much`
      : `Hi ${name},\n\nFollowing up again on ${ref} for ${m(r.invoiceAmount)}, now ${number(v.daysLate)} days overdue. Under the agreed terms a late fee of ${m(r.lateFee)} has accrued, bringing the total to ${m(r.totalDue)}.\n\nPlease arrange payment this week, or let me know today if there is a problem I should know about.\n\nBest regards`;
    return { overline: "Late fee / accrued", primary: m(r.totalDue),
      subtitle: `${m(r.invoiceAmount)} invoice + ${m(r.lateFee)} late fee across ${number(r.chargeableDays)} chargeable days.`,
      details: [["Invoice amount", m(r.invoiceAmount)], ["Chargeable days", number(r.chargeableDays)],
        ["Interest accrued", m(r.interest)], ["Flat fee", m(r.flatFee)],
        ["Total late fee", m(r.lateFee)], ["Total due", m(r.totalDue)]],
      footnote: "A late fee only holds if it was in the agreed terms. The reminder matters more than the fee.",
      script, scriptTitle: "Reminder script — edit before sending",
      copyText: `WorkWorth late fee\nInvoice: ${m(r.invoiceAmount)}\nLate fee: ${m(r.lateFee)}\nTotal due: ${m(r.totalDue)}` };
  }
  throw new Error("Unknown calculator.");
}

// ---------- documents (quote / invoice) and billable entries ----------
let lineNumber = 2;
function newLineItem(index) {
  const row = document.createElement("div");
  row.className = "line-item"; row.dataset.lineItem = "";
  const fields = [
    { key: "description", label: "Description", type: "text" },
    { key: "quantity", label: "Quantity", type: "number", min: "0.01", value: "1" },
    { key: "price", label: "Unit price", type: "number", min: "0" },
  ];
  for (const field of fields) {
    const wrap = document.createElement("div"); wrap.className = "field";
    const id = `line-${field.key}-${index}`;
    const label = document.createElement("label"); label.htmlFor = id; label.textContent = field.label;
    const input = document.createElement("input");
    input.id = id; input.type = field.type; input.required = true;
    input.dataset[`line${field.key[0].toUpperCase()}${field.key.slice(1)}`] = "";
    if (field.type === "number") { input.inputMode = "decimal"; input.step = "any"; input.min = field.min; }
    if (field.value) input.value = field.value;
    input.setAttribute("aria-invalid", "false");
    wrap.append(label, input); row.append(wrap);
  }
  const remove = document.createElement("button");
  remove.type = "button"; remove.className = "remove-line"; remove.dataset.removeLine = "";
  remove.setAttribute("aria-label", `Remove line item ${index}`); remove.textContent = "Remove";
  row.append(remove);
  return row;
}
function newEntry(index) {
  const row = document.createElement("div");
  row.className = "entry-row"; row.dataset.entry = "";
  const descWrap = document.createElement("div"); descWrap.className = "field";
  const descLabel = document.createElement("label");
  descLabel.htmlFor = `entry-desc-${index}`; descLabel.textContent = "What was it?";
  const desc = document.createElement("input");
  desc.id = descLabel.htmlFor; desc.dataset.entryDescription = "";
  desc.placeholder = "Client work, admin, calls…";
  descWrap.append(descLabel, desc);
  const hoursWrap = document.createElement("div"); hoursWrap.className = "field";
  const hoursLabel = document.createElement("label");
  hoursLabel.htmlFor = `entry-hours-${index}`; hoursLabel.textContent = "Hours";
  const hours = document.createElement("input");
  hours.id = hoursLabel.htmlFor; hours.type = "number"; hours.min = "0"; hours.step = "any";
  hours.inputMode = "decimal"; hours.required = true; hours.dataset.entryHours = "";
  hours.setAttribute("aria-invalid", "false");
  hoursWrap.append(hoursLabel, hours);
  const billableLabel = document.createElement("label"); billableLabel.className = "entry-billable";
  const billable = document.createElement("input");
  billable.type = "checkbox"; billable.checked = true; billable.dataset.entryBillable = "";
  billableLabel.append(billable, document.createTextNode(" Billable"));
  const remove = document.createElement("button");
  remove.type = "button"; remove.className = "remove-line"; remove.dataset.removeEntry = "";
  remove.setAttribute("aria-label", `Remove entry ${index}`); remove.textContent = "Remove";
  row.append(descWrap, hoursWrap, billableLabel, remove);
  return row;
}
function renumberRows(form) {
  $$(form, "[data-line-item]").forEach((row, i) => {
    $(row, "[data-remove-line]")?.setAttribute("aria-label", `Remove line item ${i + 1}`);
  });
  $$(form, "[data-entry]").forEach((row, i) => {
    $(row, "[data-remove-entry]")?.setAttribute("aria-label", `Remove entry ${i + 1}`);
  });
}

function updateDocument(form, shouldFocus = false) {
  const kind = form.dataset.calculator;
  const { values, errors } = validateFields(form);
  for (const row of $$(form, "[data-line-item]")) {
    const description = $(row, "[data-line-description]");
    const quantity = $(row, "[data-line-quantity]");
    const price = $(row, "[data-line-price]");
    const checks = [
      [description, description.value.trim() ? "" : "Enter a description."],
      [quantity, Number(quantity.value) > 0 ? "" : "Quantity must be greater than 0."],
      [price, price.value !== "" && Number(price.value) >= 0 ? "" : "Enter a valid price."],
    ];
    for (const [input, message] of checks) {
      setFieldError(input, message, form.dataset.attempted === "true" || touched.has(input));
      if (message) errors.push({ input, message });
    }
  }
  const secondName = kind === "invoice" ? "dueDate" : "expirationDate";
  if (values.docDate && values[secondName] && values[secondName] < values.docDate) {
    const input = $(form, `[data-field="${secondName}"]`);
    const message = kind === "invoice" ? "Due date must be on or after the issue date."
      : "Valid-through date must be on or after the quote date.";
    setFieldError(input, message, form.dataset.attempted === "true" || touched.has(input));
    errors.push({ input, message });
  }
  if (errors.length) {
    if (form.dataset.attempted === "true") {
      showPanelError("Complete the highlighted details before previewing.");
      if (shouldFocus) errors[0].input.focus();
    } else setEmpty(true);
    return;
  }
  try {
    const items = $$(form, "[data-line-item]").map((row) => ({
      description: $(row, "[data-line-description]").value,
      quantity: $(row, "[data-line-quantity]").value,
      unitPrice: $(row, "[data-line-price]").value,
    }));
    const doc = calculateQuote(items, {
      discountRate: values.discountRate || 0, taxRate: values.taxRate || 0,
      amountPaid: values.amountPaid || 0,
    });
    const c = values.currency || "USD";
    const m = (x) => money(x, c);
    const p = panel();
    $(p, "[data-result-empty]").hidden = true;
    $(p, "[data-result-error]").hidden = true;
    const preview = $(p, "[data-quote-preview]");
    preview.hidden = false;
    const docName = kind === "invoice" ? "Invoice" : "Quote";
    $(preview, "[data-preview-brand]").textContent = docName;
    $(preview, "[data-preview-number]").textContent = values.docNumber ? `No. ${values.docNumber}` : "";
    $(preview, "[data-preview-project]").textContent = values.projectName;
    const desc = $(preview, "[data-preview-description]");
    desc.textContent = values.projectDescription || "";
    desc.hidden = !values.projectDescription;
    $(preview, "[data-preview-freelancer]").textContent = values.freelancerName;
    $(preview, "[data-preview-client]").textContent = values.clientName;
    $(preview, "[data-preview-date]").textContent = textDate(values.docDate);
    $(preview, "[data-preview-second-label]").textContent = kind === "invoice" ? "Due date" : "Valid through";
    $(preview, "[data-preview-second-date]").textContent = textDate(values[secondName]);
    const tbody = $(preview, "[data-preview-items]");
    tbody.replaceChildren();
    for (const item of doc.items) {
      const tr = document.createElement("tr");
      for (const text of [item.description, number(item.quantity), m(item.unitPrice), m(item.lineTotal)]) {
        const td = document.createElement("td"); td.textContent = text; tr.append(td);
      }
      tbody.append(tr);
    }
    const tfoot = $(preview, "[data-preview-totals]");
    tfoot.replaceChildren();
    const totalRows = [["Subtotal", m(doc.subtotal)]];
    if (doc.discountAmount) totalRows.push(["Discount", `−${m(doc.discountAmount)}`]);
    if (doc.taxAmount) totalRows.push([`Tax (${number(values.taxRate)}%)`, m(doc.taxAmount)]);
    totalRows.push([kind === "invoice" ? "Invoice total" : "Quote total", m(doc.total)]);
    if (kind === "invoice" && doc.amountPaid) {
      totalRows.push(["Already paid", `−${m(doc.amountPaid)}`], ["Balance due", m(doc.balanceDue)]);
    }
    for (const [label, value] of totalRows) {
      const tr = document.createElement("tr");
      const th = document.createElement("th"); th.colSpan = 3; th.textContent = label;
      const td = document.createElement("td"); td.textContent = value;
      tr.append(th, td); tfoot.append(tr);
    }
    const termsWrap = $(preview, "[data-preview-terms-wrap]");
    termsWrap.replaceChildren();
    for (const [label, value] of [["Payment terms", values.paymentTerms], ["Notes", values.notes]]) {
      if (!value) continue;
      const para = document.createElement("p");
      const strong = document.createElement("strong"); strong.textContent = `${label}: `;
      para.append(strong, document.createTextNode(value));
      termsWrap.append(para);
    }
    const headline = kind === "invoice" && doc.amountPaid ? doc.balanceDue : doc.total;
    p.dataset.copyText = `${docName}: ${values.projectName}\nFrom: ${values.freelancerName}\nFor: ${values.clientName}\nTotal: ${m(doc.total)}${kind === "invoice" && doc.amountPaid ? `\nBalance due: ${m(doc.balanceDue)}` : ""}`;
    p.dataset.csvText = doc.items.map((i) => `"${i.description.replaceAll('"', '""')}",${i.quantity},${i.unitPrice},${i.lineTotal}`).join("\n")
      + `\n"Total",,,${doc.total}`;
    announce(`${docName} total ${m(headline)}`);
  } catch (error) {
    showPanelError(error.message || "Check the details and try again.");
  }
}

function updateBillable(form, shouldFocus = false) {
  const { values, errors } = validateFields(form);
  const entries = [];
  for (const row of $$(form, "[data-entry]")) {
    const hours = $(row, "[data-entry-hours]");
    const message = hours.value !== "" && Number(hours.value) >= 0 ? "" : "Enter hours (0 or more).";
    setFieldError(hours, message, form.dataset.attempted === "true" || touched.has(hours));
    if (message) errors.push({ input: hours, message });
    entries.push({ description: $(row, "[data-entry-description]").value,
      hours: hours.value, billable: $(row, "[data-entry-billable]").checked });
  }
  if (errors.length) {
    if (form.dataset.attempted === "true") {
      showPanelError("Review the highlighted fields, then calculate again.");
      if (shouldFocus) errors[0].input.focus();
    } else setEmpty(true);
    return;
  }
  try {
    const c = values.currency || "USD";
    const m = (x) => money(x, c);
    const r = calculateBillableHours(entries, { hourlyRate: values.hourlyRate, roundingMinutes: Number(values.roundingMinutes || 0) });
    renderResult({
      overline: "Billable hours / total", primary: m(r.amountToBill),
      subtitle: `${number(r.roundedBillableHours)} billable hours to invoice, out of ${number(r.totalHours)} worked.`,
      details: [["Billable hours", `${number(r.billableHours)} hours`],
        ["Rounded billable hours", `${number(r.roundedBillableHours)} hours`],
        ["Rounding added", `${number(r.roundingAddedHours)} hours`],
        ["Non-billable hours", `${number(r.nonBillableHours)} hours`],
        ["Billable share", `${number(r.billableShare)}%`],
        ["Amount to bill", m(r.amountToBill)],
        ["Effective rate (all hours)", `${m(r.effectiveRate)} / hour`],
        ...r.rows.map((row) => [row.description, row.billable ? `${number(row.roundedHours)} h · ${m(row.amount)}` : `${number(row.hours)} h · not billed`])],
      footnote: "The effective rate is the honest one: it prices the admin and marketing hours too.",
      copyText: `WorkWorth billable hours\nBillable: ${number(r.roundedBillableHours)} hours\nAmount to bill: ${m(r.amountToBill)}\nEffective rate: ${m(r.effectiveRate)} / hour`,
    });
  } catch (error) {
    showPanelError(error.message || "Check the values and try again.");
  }
}

// ---------- share / save / export ----------
// Clipboard API needs a secure context and sometimes a permission the
// browser just won't grant. Fall back to the old textarea trick so the
// copy buttons never silently do nothing.
async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true; } catch { /* fall through */ }
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed"; ta.style.opacity = "0";
  document.body.append(ta);
  ta.select();
  let ok = false;
  try { ok = document.execCommand("copy"); } catch { ok = false; }
  ta.remove();
  return ok;
}

function formState(form) {
  const state = {};
  for (const input of $$(form, "[data-field]")) {
    if (input.value !== "") state[input.name] = input.value;
  }
  const kind = form.dataset.calculator;
  if (kind === "quote" || kind === "invoice") {
    state.items = $$(form, "[data-line-item]").map((row) => [
      $(row, "[data-line-description]").value,
      $(row, "[data-line-quantity]").value,
      $(row, "[data-line-price]").value,
    ]);
  }
  if (kind === "billable") {
    state.entries = $$(form, "[data-entry]").map((row) => [
      $(row, "[data-entry-description]").value,
      $(row, "[data-entry-hours]").value,
      $(row, "[data-entry-billable]").checked ? "1" : "0",
    ]);
  }
  return state;
}
// Build a share link only when the user asks for one. Form data goes
// in the fragment (after #), never the query string: fragments are not
// sent to the server on refresh and stay out of server logs. Writing
// inputs into the address bar on every calculation would also leave
// client names and amounts sitting in browser history, which breaks
// the promise that numbers stay in the browser.
function shareUrl(form) {
  const state = formState(form);
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(state)) {
    params.set(key, Array.isArray(value) ? JSON.stringify(value) : value);
  }
  const embed = new URLSearchParams(location.search).get("embed");
  const query = embed ? `?embed=${encodeURIComponent(embed)}` : "";
  return `${location.origin}${location.pathname}${query}#${params.toString()}`;
}
function applyState(form, state) {
  const kind = form.dataset.calculator;
  for (const [key, value] of Object.entries(state)) {
    if (key === "items" || key === "entries") continue;
    const input = form.querySelector(`[data-field="${key}"]`);
    if (input) input.value = value;
  }
  if ((kind === "quote" || kind === "invoice") && Array.isArray(state.items) && state.items.length) {
    const wrap = $(form, "[data-line-items]");
    wrap.replaceChildren();
    state.items.forEach((item) => {
      const row = newLineItem(++lineNumber);
      const [description, quantity, price] = Array.isArray(item)
        ? item : [item.description, item.quantity, item.unitPrice];
      $(row, "[data-line-description]").value = description || "";
      $(row, "[data-line-quantity]").value = quantity || "1";
      $(row, "[data-line-price]").value = price || "";
      wrap.append(row);
    });
    renumberRows(form);
  }
  if (kind === "billable" && Array.isArray(state.entries) && state.entries.length) {
    const wrap = $(form, "[data-entries]");
    wrap.replaceChildren();
    state.entries.forEach((entry) => {
      const row = newEntry(++lineNumber);
      const [description, hours, billable] = Array.isArray(entry)
        ? entry : [entry.description, entry.hours, entry.billable ? "1" : "0"];
      $(row, "[data-entry-description]").value = description || "";
      $(row, "[data-entry-hours]").value = hours || "";
      $(row, "[data-entry-billable]").checked = billable === "1" || billable === true;
      wrap.append(row);
    });
    renumberRows(form);
  }
}
function runForm(form, shouldFocus = false) {
  const kind = form.dataset.calculator;
  if (kind === "quote" || kind === "invoice") { updateDocument(form, shouldFocus); return; }
  if (kind === "billable") { updateBillable(form, shouldFocus); return; }
  const { values, errors } = validateFields(form);
  if (errors.length) {
    if (form.dataset.attempted === "true") {
      showPanelError("Review the highlighted fields, then calculate again.");
      if (shouldFocus) errors[0].input.focus();
    } else setEmpty(true);
    return;
  }
  try {
    renderResult(viewFor(kind, values));
  } catch (error) {
    showPanelError(error.message || "Check the values and try again.");
  }
}
function fillExample(form) {
  const kind = form.dataset.calculator;
  const example = { ...EXAMPLES[kind] };
  if (kind === "quote") { example.docDate = isoDate(); example.expirationDate = isoDate(30); }
  if (kind === "invoice") { example.docDate = isoDate(); example.dueDate = isoDate(14); }
  form.dataset.attempted = "false";
  applyState(form, example);
  const status = $(form, "[data-sample-status]");
  if (status) status.textContent = "Illustrative example loaded. Replace these values with your own.";
  runForm(form);
}

function savedKey(kind) { return `ww-saved-${kind}`; }
function loadSaved(kind) {
  try { return JSON.parse(localStorage.getItem(savedKey(kind)) || "[]"); } catch { return []; }
}
function renderSaved(form) {
  const wrap = $(document, "[data-saved-scenarios]");
  if (!wrap) return;
  const kind = form.dataset.calculator;
  const saved = loadSaved(kind);
  wrap.hidden = saved.length === 0;
  const list = $(wrap, "[data-saved-list]");
  list.replaceChildren();
  saved.forEach((entry, index) => {
    const li = document.createElement("li");
    const label = document.createElement("span");
    label.textContent = entry.label;
    const load = document.createElement("button");
    load.type = "button"; load.className = "text-button"; load.textContent = "Load";
    load.addEventListener("click", () => { applyState(form, entry.state); runForm(form); });
    const del = document.createElement("button");
    del.type = "button"; del.className = "text-button"; del.textContent = "Delete";
    del.setAttribute("aria-label", `Delete saved scenario ${entry.label}`);
    del.addEventListener("click", () => {
      const next = loadSaved(kind); next.splice(index, 1);
      try { localStorage.setItem(savedKey(kind), JSON.stringify(next)); } catch { /* ignore */ }
      renderSaved(form);
    });
    li.append(label, load, del);
    list.append(li);
  });
}

// ---------- wire up forms ----------
for (const form of $$(document, "form[data-calculator]")) {
  const kind = form.dataset.calculator;
  form.dataset.attempted = "false";

  // Prefill rate fields from the saved hourly-rate result (chaining).
  try {
    const savedRate = JSON.parse(localStorage.getItem("ww-rate") || "null");
    if (savedRate?.rate) {
      for (const name of ["hourlyRate", "currentRate"]) {
        const input = form.querySelector(`[data-field="${name}"]`);
        if (input && !input.value && kind !== "hourly") input.value = savedRate.rate;
      }
      const currency = form.querySelector('[data-field="currency"]');
      if (currency && savedRate.currency) currency.value = savedRate.currency;
    }
  } catch { /* ignore */ }

  // Quote -> invoice handoff.
  if (kind === "invoice") {
    try {
      const draft = JSON.parse(sessionStorage.getItem("ww-quote-draft") || "null");
      if (draft) {
        applyState(form, draft);
        sessionStorage.removeItem("ww-quote-draft");
        const status = $(form, "[data-sample-status]");
        if (status) status.textContent = "Brought over from your quote. Add the invoice number and due date.";
      }
    } catch { /* ignore */ }
  }

  // Restore from share link. Current links carry data in the fragment;
  // older links used the query string, so read that too -- then scrub
  // it from the address bar so the data stops travelling to the server.
  const fromHash = location.hash.length > 1;
  const params = new URLSearchParams(fromHash ? location.hash.slice(1) : location.search);
  if (!fromHash && [...params.keys()].some((k) => k !== "embed")) {
    const embed = params.get("embed");
    history.replaceState(null, "", location.pathname + (embed ? `?embed=${encodeURIComponent(embed)}` : ""));
  }
  const state = {};
  for (const [key, value] of params.entries()) {
    if (key === "embed") continue;
    if (key === "items" || key === "entries") {
      try { state[key] = JSON.parse(value); } catch { /* ignore */ }
    } else state[key] = value;
  }
  if (Object.keys(state).length) {
    applyState(form, state);
    runForm(form);
  }

  form.addEventListener("input", (event) => {
    if (!event.target.matches("input, select, textarea")) return;
    touched.add(event.target);
    const status = $(form, "[data-sample-status]");
    if (status && status.textContent.startsWith("Illustrative")) {
      status.textContent = "Example changed. Results use the values shown.";
    }
    runForm(form);
  });
  form.addEventListener("change", (event) => {
    if (event.target.matches("input, select, textarea")) { touched.add(event.target); runForm(form); }
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    form.dataset.attempted = "true";
    runForm(form, true);
  });
  form.addEventListener("reset", () => {
    window.setTimeout(() => {
      form.dataset.attempted = "false";
      if (kind === "quote" || kind === "invoice") {
        $(form, "[data-line-items]").replaceChildren(newLineItem(++lineNumber));
      }
      if (kind === "billable") {
        $(form, "[data-entries]").replaceChildren(newEntry(++lineNumber), newEntry(++lineNumber));
      }
      renumberRows(form);
      setEmpty(true);
      history.replaceState(null, "", location.pathname);
      const status = $(form, "[data-sample-status]");
      if (status) status.textContent = "";
      for (const input of $$(form, "input, select, textarea")) setFieldError(input, "", false);
      renderSaved(form);
    }, 0);
  });
  $(form, "[data-load-example]")?.addEventListener("click", () => fillExample(form));
  $(form, "[data-add-line]")?.addEventListener("click", () => {
    const row = newLineItem(++lineNumber);
    $(form, "[data-line-items]").append(row);
    renumberRows(form);
    $(row, "[data-line-description]").focus();
  });
  $(form, "[data-add-entry]")?.addEventListener("click", () => {
    const row = newEntry(++lineNumber);
    $(form, "[data-entries]").append(row);
    renumberRows(form);
    $(row, "[data-entry-description]").focus();
  });
  form.addEventListener("click", (event) => {
    const removeLine = event.target.closest("[data-remove-line]");
    const removeEntry = event.target.closest("[data-remove-entry]");
    const button = removeLine || removeEntry;
    if (!button) return;
    const row = button.closest("[data-line-item], [data-entry]");
    const siblings = $$(form, removeLine ? "[data-line-item]" : "[data-entry]");
    if (siblings.length === 1) {
      for (const input of $$(row, "input")) {
        if (input.type === "checkbox") input.checked = true;
        else input.value = input.matches("[data-line-quantity]") ? "1" : "";
      }
    } else {
      const nextFocus = row.nextElementSibling?.querySelector("input")
        || row.previousElementSibling?.querySelector("input");
      row.remove();
      nextFocus?.focus();
    }
    renumberRows(form);
    runForm(form);
  });

  renderSaved(form);

  const p = panel();
  const status = () => $(p, "[data-copy-status]");
  const setStatus = (text) => { const s = status(); if (s) s.textContent = text; };
  $(p, "[data-copy-result]")?.addEventListener("click", async () => {
    if (!p.dataset.copyText) return;
    setStatus(await copyText(p.dataset.copyText) ? "Breakdown copied." : "Clipboard unavailable — select and copy the result text instead.");
  });
  $(p, "[data-copy-script]")?.addEventListener("click", async () => {
    if (!p.dataset.scriptText) return;
    setStatus(await copyText(p.dataset.scriptText) ? "Script copied." : "Clipboard unavailable — select and copy the script instead.");
  });
  $(p, "[data-share-link]")?.addEventListener("click", async () => {
    setStatus(await copyText(shareUrl(form)) ? "Share link copied. It contains these inputs." : "Clipboard unavailable, so the share link could not be copied.");
  });
  $(p, "[data-save-scenario]")?.addEventListener("click", () => {
    const saved = loadSaved(kind);
    const primary = $(p, "[data-result-primary]")?.textContent || "Scenario";
    saved.unshift({ label: `${primary} · ${new Date().toLocaleDateString("en-GB")}`, state: formState(form) });
    try {
      localStorage.setItem(savedKey(kind), JSON.stringify(saved.slice(0, 12)));
      setStatus("Saved on this device.");
    } catch { setStatus("Saving is unavailable in this browser mode."); }
    renderSaved(form);
  });
  $(p, "[data-download-csv]")?.addEventListener("click", () => {
    if (!p.dataset.csvText) return;
    const blob = new Blob([p.dataset.csvText], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url; link.download = `workworth-${kind}.csv`;
    link.click();
    URL.revokeObjectURL(url);
    setStatus("CSV downloaded.");
  });
  $(p, "[data-print-quote]")?.addEventListener("click", () => window.print());
  $(p, "[data-convert-invoice]")?.addEventListener("click", () => {
    try { sessionStorage.setItem("ww-quote-draft", JSON.stringify(formState(form))); } catch { /* ignore */ }
  });
}
