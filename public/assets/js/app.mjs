import { calculateHourlyRate, calculateProjectPrice, calculateIncome, calculatePlatformFee, calculateRetainer, calculateQuote } from "./calculators.mjs";

const EXAMPLES = {
  hourly: { currency: "USD", takeHome: "60000", expenses: "12000", taxRate: "20", workingWeeks: "48", daysPerWeek: "5", billableHoursPerDay: "6" },
  project: { currency: "USD", baseHours: "20", revisionHours: "4", hourlyRate: "80", contingencyRate: "10", rushRate: "15", expenses: "120" },
  income: { currency: "USD", grossRevenue: "10000", platformRate: "8", platformFixed: "0", processingRate: "0", processingFixed: "0", expenses: "2700", taxRate: "20" },
  fee: { currency: "USD", grossAmount: "1000", feeRate: "10", fixedFee: "0" },
  retainer: { currency: "USD", includedHours: "20", hourlyRate: "100", expectedHours: "18", reservedHours: "22", discountRate: "10", premiumRate: "0" },
  quote: { currency: "USD", freelancerName: "Studio Example", clientName: "Client Example", projectName: "Brand identity concept", projectDescription: "Illustrative scope only — replace before sharing.", quoteDate: "2026-12-23", expirationDate: "2027-01-22", paymentTerms: "50% to begin; balance on delivery.", notes: "Sample quote. Replace all details before sending.", items: [{ description: "Identity design", quantity: "1", unitPrice: "750" }, { description: "Brand guide", quantity: "1", unitPrice: "350" }] }
};

const touched = new WeakSet();
const $ = (root, selector) => root.querySelector(selector);
const $$ = (root, selector) => [...root.querySelectorAll(selector)];

function money(value, currency) {
  try {
    return new Intl.NumberFormat("en-US", { style: "currency", currency, maximumFractionDigits: 2 }).format(value);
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

function findErrorElement(input) {
  const id = input.id ? `${input.id}-error` : `${input.name}-error`;
  let error = document.getElementById(id);
  if (!error) {
    error = document.createElement("p");
    error.id = id;
    error.className = "field-error";
    error.hidden = true;
    input.insertAdjacentElement("afterend", error);
    const described = input.getAttribute("aria-describedby");
    input.setAttribute("aria-describedby", [described, id].filter(Boolean).join(" "));
  }
  error.setAttribute("aria-live", "polite");
  return error;
}

function setFieldError(input, message, visible) {
  const error = findErrorElement(input);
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
      else if (input.validity.stepMismatch) message = `Use increments of ${input.step}.`;
      values[input.name] = parsed;
    } else if (input.type === "number") {
      values[input.name] = 0;
    } else {
      values[input.name] = String(raw).trim();
    }
    const show = Boolean(form.dataset.attempted === "true" || touched.has(input));
    setFieldError(input, message, show);
    if (message) errors.push({ input, message });
  }
  return { values, errors };
}

function setEmpty(panel, show = true) {
  const empty = $(panel, "[data-result-empty]");
  if (empty) empty.hidden = !show;
  const error = $(panel, "[data-result-error]");
  if (error) error.hidden = true;
  const content = $(panel, "[data-result-content]");
  if (content) content.hidden = true;
}

function showPanelError(panel, message) {
  const empty = $(panel, "[data-result-empty]");
  const error = $(panel, "[data-result-error]");
  const content = $(panel, "[data-result-content]");
  if (empty) empty.hidden = true;
  if (content) content.hidden = true;
  if (error) {
    error.textContent = message;
    error.hidden = false;
  }
}

function renderResult(panel, { overline, primary, subtitle, details, footnote, copyText }) {
  const content = $(panel, "[data-result-content]");
  const empty = $(panel, "[data-result-empty]");
  const error = $(panel, "[data-result-error]");
  if (empty) empty.hidden = true;
  if (error) error.hidden = true;
  content.hidden = false;
  $(content, "[data-result-overline]").textContent = overline;
  $(content, "[data-result-primary]").textContent = primary;
  $(content, "[data-result-subtitle]").textContent = subtitle;
  $(content, "[data-result-footnote]").textContent = footnote || "";
  const dl = $(content, "[data-result-details]");
  dl.replaceChildren();
  for (const [label, value] of details) {
    const dt = document.createElement("dt");
    const dd = document.createElement("dd");
    dt.textContent = label;
    dd.textContent = value;
    dl.append(dt, dd);
  }
  panel.dataset.copyText = copyText;
}

function value(values, key) {
  return values[key] ?? 0;
}

function runCalculator(form, shouldFocus = false) {
  const panel = $(document, ".result-panel");
  const { values, errors } = validateFields(form);
  if (errors.length) {
    if (form.dataset.attempted === "true") {
      showPanelError(panel, "Review the highlighted fields, then calculate again.");
      if (shouldFocus) errors[0].input.focus();
    } else if (touched.has(errors[0].input)) {
      setEmpty(panel, true);
    }
    return;
  }
  const kind = form.dataset.calculator;
  const currency = values.currency || "USD";
  try {
    let view;
    if (kind === "hourly") {
      const r = calculateHourlyRate({ takeHome: values.takeHome, expenses: values.expenses, taxRate: values.taxRate, workingWeeks: values.workingWeeks, daysPerWeek: values.daysPerWeek, billableHoursPerDay: values.billableHoursPerDay });
      view = { overline: "HOURLY RATE / ESTIMATE", primary: `${money(r.suggestedHourlyRate, currency)} / hour`, subtitle: "A starting rate based on your annual target and billable capacity.", details: [["Annual billable hours", `${number(r.annualBillableHours)} hours`], ["Take-home target", money(values.takeHome, currency)], ["Annual business expenses", money(values.expenses, currency)], ["Estimated tax gross-up", money(r.incomeGrossUp, currency)], ["Required annual revenue", money(r.requiredAnnualRevenue, currency)]], footnote: "Simplified planning estimate. Tax treatment varies by location.", copyText: `WorkWorth hourly rate estimate\nRate: ${money(r.suggestedHourlyRate, currency)} / hour\nAnnual billable hours: ${number(r.annualBillableHours)}\nRequired annual revenue: ${money(r.requiredAnnualRevenue, currency)}\nTake-home target: ${money(values.takeHome, currency)}\nExpenses: ${money(values.expenses, currency)}\nEstimated tax rate: ${number(values.taxRate)}%` };
    } else if (kind === "project") {
      const r = calculateProjectPrice({ baseHours: values.baseHours, revisionHours: values.revisionHours, hourlyRate: values.hourlyRate, contingencyRate: values.contingencyRate, rushRate: values.rushRate, expenses: values.expenses });
      view = { overline: "PROJECT ESTIMATE", primary: money(r.estimatedQuote, currency), subtitle: "Your estimate, with labor adjustments separated from expenses.", details: [["Base + revision hours", `${number(values.baseHours + values.revisionHours)} hours`], ["Labor subtotal", money(r.laborSubtotal, currency)], ["Contingency + rush adjustment", money(r.contingencyAmount, currency)], ["Additional expenses", money(r.additionalExpenses, currency)], ["Estimated quote", money(r.estimatedQuote, currency)]], footnote: "Revisions are counted only when included in the hour estimate.", copyText: `WorkWorth project estimate\nEstimated quote: ${money(r.estimatedQuote, currency)}\nLabor subtotal: ${money(r.laborSubtotal, currency)}\nContingency and rush adjustment: ${money(r.contingencyAmount, currency)}\nAdditional expenses: ${money(r.additionalExpenses, currency)}` };
    } else if (kind === "income") {
      const r = calculateIncome({ grossRevenue: values.grossRevenue, platformRate: values.platformRate, platformFixed: values.platformFixed, processingRate: values.processingRate, processingFixed: values.processingFixed, expenses: values.expenses, taxRate: values.taxRate });
      const primary = r.estimatedOperatingLoss > 0 ? `${money(r.estimatedOperatingLoss, currency)} operating loss` : `${money(r.estimatedTakeHome, currency)} estimated take-home`;
      view = { overline: r.estimatedOperatingLoss > 0 ? "NET RESULT / LOSS" : "NET RESULT / ESTIMATE", primary, subtitle: r.estimatedOperatingLoss > 0 ? "Fees and expenses exceed revenue in this estimate." : "After the fees, expenses, and estimated tax entered below.", details: [["Gross revenue", money(r.grossRevenue, currency)], ["Platform fee", money(r.platformFee, currency)], ["Payment processing fee", money(r.processingFee, currency)], ["Business expenses", money(r.businessExpenses, currency)], ["Net result before tax", money(r.netResultBeforeTax, currency)], ["Estimated taxable profit", money(r.estimatedTaxableProfit, currency)], ["Estimated operating loss", money(r.estimatedOperatingLoss, currency)], ["Estimated tax", money(r.estimatedTax, currency)], ["Estimated take-home", money(r.estimatedTakeHome, currency)]], footnote: "Simplified estimate. Actual tax rules and deductible costs vary by location.", copyText: `WorkWorth freelance income estimate\nGross revenue: ${money(r.grossRevenue, currency)}\nPlatform fee: ${money(r.platformFee, currency)}\nProcessing fee: ${money(r.processingFee, currency)}\nExpenses: ${money(r.businessExpenses, currency)}\nNet before tax: ${money(r.netResultBeforeTax, currency)}\nTaxable profit: ${money(r.estimatedTaxableProfit, currency)}\nOperating loss: ${money(r.estimatedOperatingLoss, currency)}\nEstimated tax: ${money(r.estimatedTax, currency)}\nEstimated take-home: ${money(r.estimatedTakeHome, currency)}` };
    } else if (kind === "fee") {
      const r = calculatePlatformFee({ grossAmount: values.grossAmount, feeRate: values.feeRate, fixedFee: values.fixedFee });
      view = { overline: "CONTRACT FEE / USER-ENTERED RATE", primary: money(r.feeAmount, currency), subtitle: `Estimated fee at ${number(r.feeRate)}%${r.fixedFee ? ` plus ${money(r.fixedFee, currency)} fixed` : ""}.`, details: [["Gross amount", money(r.grossAmount, currency)], ["Fee rate entered", `${number(r.feeRate)}%`], ["Additional fixed fee", money(r.fixedFee, currency)], ["Estimated fee", money(r.feeAmount, currency)], ["Amount after this fee", money(r.amountAfterFee, currency)]], footnote: "Enter the exact rate shown for your contract. The published range is not an individual contract quote.", copyText: `WorkWorth contract fee estimate\nGross amount: ${money(r.grossAmount, currency)}\nUser-entered rate: ${number(r.feeRate)}%\nEstimated fee: ${money(r.feeAmount, currency)}\nAmount after fee: ${money(r.amountAfterFee, currency)}` };
    } else if (kind === "retainer") {
      const r = calculateRetainer({ includedHours: values.includedHours, hourlyRate: values.hourlyRate, expectedHours: values.expectedHours || null, reservedHours: values.reservedHours || null, discountRate: values.discountRate, premiumRate: values.premiumRate });
      const details = [["Baseline monthly amount", money(r.baseline, currency)], ["Included hours", `${number(r.includedHours)} hours`], ["Effective rate / included hour", `${money(r.effectiveRateByIncludedHours, currency)} / hour`]];
      if (r.expectedHours) details.push(["Expected hours", `${number(r.expectedHours)} hours`], ["Effective rate / expected hour", `${money(r.effectiveRateByExpectedHours, currency)} / hour`]);
      if (r.reservedHours !== null) details.push(["Capacity reserved", `${number(r.reservedHours)} hours (shown separately)`]);
      details.push(["Discount", `${number(r.discountRate)}%`], ["Premium", `${number(r.premiumRate)}%`]);
      view = { overline: "MONTHLY RETAINER / ESTIMATE", primary: `${money(r.monthlyEstimate, currency)} / month`, subtitle: "Capacity and adjustments are shown separately.", details, footnote: "Reserved capacity is not counted as additional included work.", copyText: `WorkWorth monthly retainer estimate\nMonthly estimate: ${money(r.monthlyEstimate, currency)}\nEffective rate per included hour: ${money(r.effectiveRateByIncludedHours, currency)}\n${r.expectedHours ? `Effective rate per expected hour: ${money(r.effectiveRateByExpectedHours, currency)}\n` : ""}Included hours: ${number(r.includedHours)}\nReserved capacity: ${r.reservedHours === null ? "not entered" : `${number(r.reservedHours)} hours`}` };
    }
    renderResult(panel, view);
  } catch (error) {
    showPanelError(panel, error.message || "Check the values and try again.");
  }
}

function lineError(input, message, show) {
  setFieldError(input, message, show);
}

function newLineItem(index) {
  const row = document.createElement("div");
  row.className = "line-item";
  row.dataset.lineItem = "";
  const fields = [
    { key: "description", label: "Description", type: "text", required: true },
    { key: "quantity", label: "Quantity", type: "number", min: "0.01", step: "0.01", value: "1", required: true },
    { key: "price", label: "Unit price", type: "number", min: "0", step: "0.01", required: true }
  ];
  for (const field of fields) {
    const wrapper = document.createElement("div");
    wrapper.className = "field";
    const id = `line-${field.key}-${index}`;
    const label = document.createElement("label");
    label.htmlFor = id;
    label.textContent = field.label;
    const input = document.createElement("input");
    input.id = id;
    input.type = field.type;
    input.dataset[`line${field.key[0].toUpperCase()}${field.key.slice(1)}`] = "";
    if (field.type === "number") input.inputMode = "decimal";
    if (field.min) input.min = field.min;
    if (field.step) input.step = field.step;
    if (field.value) input.value = field.value;
    if (field.required) input.required = true;
    input.setAttribute("aria-invalid", "false");
    wrapper.append(label, input);
    row.append(wrapper);
  }
  const remove = document.createElement("button");
  remove.type = "button";
  remove.className = "remove-line";
  remove.dataset.removeLine = "";
  remove.setAttribute("aria-label", `Remove line item ${index}`);
  remove.textContent = "Remove";
  row.append(remove);
  return row;
}

let lineNumber = 1;
function quoteRows(form) {
  return $$(form, "[data-line-item]");
}

function validateQuote(form) {
  const { values, errors } = validateFields(form);
  for (const input of $$(form, "[data-line-item] input")) {
    const row = input.closest("[data-line-item]");
    const description = $(row, "[data-line-description]");
    const quantity = $(row, "[data-line-quantity]");
    const price = $(row, "[data-line-price]");
    let message = "";
    if (input === description && !input.value.trim()) message = "Enter a line-item description.";
    if (input === quantity && (!Number.isFinite(Number(input.value)) || Number(input.value) <= 0)) message = "Quantity must be greater than 0.";
    if (input === price && (!Number.isFinite(Number(input.value)) || Number(input.value) < 0)) message = "Enter a valid nonnegative price.";
    const show = Boolean(form.dataset.attempted === "true" || touched.has(input));
    lineError(input, message, show);
    if (message) errors.push({ input, message });
  }
  if (values.quoteDate && values.expirationDate && values.expirationDate < values.quoteDate) {
    const input = $(form, '[data-field="expirationDate"]');
    const message = "Expiration date must be on or after the quote date.";
    setFieldError(input, message, form.dataset.attempted === "true" || touched.has(input));
    errors.push({ input, message });
  }
  return { values, errors };
}

function setText(target, value) {
  target.textContent = value || "—";
}

function updateQuote(form, shouldFocus = false) {
  const panel = $(document, ".result-panel");
  const { values, errors } = validateQuote(form);
  if (errors.length) {
    if (form.dataset.attempted === "true") {
      showPanelError(panel, "Complete the highlighted quote details before previewing.");
      if (shouldFocus) errors[0].input.focus();
    } else if ([...form.querySelectorAll("input")].some((input) => touched.has(input))) {
      setEmpty(panel, true);
    }
    return;
  }
  try {
    const items = quoteRows(form).map((row) => ({ description: $(row, "[data-line-description]").value, quantity: $(row, "[data-line-quantity]").value, unitPrice: $(row, "[data-line-price]").value }));
    const quote = calculateQuote(items);
    const currency = values.currency || "USD";
    const preview = $(panel, "[data-quote-preview]");
    $(panel, "[data-result-empty]").hidden = true;
    $(panel, "[data-result-error]").hidden = true;
    preview.hidden = false;
    setText($(preview, "[data-preview-project]"), values.projectName);
    setText($(preview, "[data-preview-description]"), values.projectDescription);
    setText($(preview, "[data-preview-freelancer]"), values.freelancerName);
    setText($(preview, "[data-preview-client]"), values.clientName);
    setText($(preview, "[data-preview-date]"), textDate(values.quoteDate));
    setText($(preview, "[data-preview-expiration]"), textDate(values.expirationDate));
    setText($(preview, "[data-preview-terms]"), values.paymentTerms);
    setText($(preview, "[data-preview-notes]"), values.notes);
    const tbody = $(preview, "[data-preview-items]");
    tbody.replaceChildren();
    for (const item of quote.items) {
      const tr = document.createElement("tr");
      for (const valueText of [item.description, number(item.quantity), money(item.unitPrice, currency), money(item.lineTotal, currency)]) {
        const td = document.createElement("td");
        td.textContent = valueText;
        tr.append(td);
      }
      tbody.append(tr);
    }
    setText($(preview, "[data-preview-total]"), money(quote.total, currency));
    panel.dataset.copyText = `Quote: ${values.projectName}\nPrepared by: ${values.freelancerName}\nPrepared for: ${values.clientName}\nTotal: ${money(quote.total, currency)}\nValid through: ${textDate(values.expirationDate)}`;
  } catch (error) {
    showPanelError(panel, error.message || "Check the quote details and try again.");
  }
}

function fillExample(form) {
  const kind = form.dataset.calculator;
  const example = EXAMPLES[kind];
  if (!example) return;
  form.dataset.attempted = "false";
  if (kind === "quote") {
    const items = $(form, "[data-line-items]");
    items.replaceChildren();
    lineNumber = 0;
    example.items.forEach((item, index) => {
      const row = newLineItem(++lineNumber);
      $(row, "[data-line-description]").value = item.description;
      $(row, "[data-line-quantity]").value = item.quantity;
      $(row, "[data-line-price]").value = item.unitPrice;
      items.append(row);
    });
  }
  for (const [key, value] of Object.entries(example)) {
    if (key === "items") continue;
    const input = form.querySelector(`[data-field="${key}"]`);
    if (input) input.value = value;
  }
  const status = $(form, "[data-sample-status]");
  if (status) status.textContent = "Illustrative example loaded. Replace these values with your own assumptions.";
  if (kind === "quote") updateQuote(form);
  else runCalculator(form);
}

function resetQuote(form) {
  const rows = $(form, "[data-line-items]");
  rows.replaceChildren(newLineItem(++lineNumber));
  const quantity = $(rows, "[data-line-quantity]");
  quantity.value = "1";
  const panel = $(document, ".result-panel");
  if (panel) setEmpty(panel, true);
  const status = $(form, "[data-sample-status]");
  if (status) status.textContent = "";
  form.dataset.attempted = "false";
}

for (const form of $$(document, "form[data-calculator]")) {
  const kind = form.dataset.calculator;
  form.dataset.attempted = "false";
  form.addEventListener("input", (event) => {
    const target = event.target;
    if (target.matches("input, select, textarea")) {
      touched.add(target);
      const sampleStatus = $(form, "[data-sample-status]");
      if (sampleStatus && sampleStatus.textContent) sampleStatus.textContent = "Example changed. Results use the values currently shown.";
      if (kind === "quote") updateQuote(form);
      else runCalculator(form);
    }
  });
  form.addEventListener("change", (event) => {
    if (event.target.matches("input, select, textarea")) {
      touched.add(event.target);
      if (kind === "quote") updateQuote(form);
      else runCalculator(form);
    }
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    form.dataset.attempted = "true";
    if (kind === "quote") updateQuote(form, true);
    else runCalculator(form, true);
  });
  form.addEventListener("reset", () => {
    window.setTimeout(() => {
      if (kind === "quote") resetQuote(form);
      else {
        form.dataset.attempted = "false";
        setEmpty($(document, ".result-panel"), true);
        const status = $(form, "[data-sample-status]");
        if (status) status.textContent = "";
        for (const input of $$(form, "input, select, textarea")) {
          touched.delete?.(input);
          setFieldError(input, "", false);
        }
      }
    }, 0);
  });
  $(form, "[data-load-example]")?.addEventListener("click", () => fillExample(form));
  $(form, "[data-add-line]")?.addEventListener("click", () => {
    const rows = $(form, "[data-line-items]");
    const row = newLineItem(++lineNumber);
    rows.append(row);
    $(row, "[data-line-description]").focus();
  });
  form.addEventListener("click", (event) => {
    const remove = event.target.closest("[data-remove-line]");
    if (!remove) return;
    const row = remove.closest("[data-line-item]");
    const rows = quoteRows(form);
    if (rows.length === 1) {
      for (const input of $$(row, "input")) input.value = input.matches("[data-line-quantity]") ? "1" : "";
    } else {
      row.remove();
    }
    updateQuote(form);
  });
}

$(document, "[data-print-quote]")?.addEventListener("click", () => window.print());
for (const button of $$(document, "[data-copy-result]")) {
  button.addEventListener("click", async () => {
    const panel = button.closest(".result-panel");
    const status = $(panel, "[data-copy-status]");
    const text = panel?.dataset.copyText;
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      if (status) status.textContent = "Breakdown copied.";
    } catch {
      if (status) status.textContent = "Clipboard access is unavailable. You can select and copy the result text.";
    }
  });
}

const menuButton = $(document, ".menu-toggle");
const primaryNav = $(document, "#primary-nav");
menuButton?.addEventListener("click", () => {
  const open = menuButton.getAttribute("aria-expanded") === "true";
  menuButton.setAttribute("aria-expanded", String(!open));
  primaryNav.classList.toggle("is-open", !open);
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
    primaryNav.classList.remove("is-open");
    menuButton.focus();
  }
});
