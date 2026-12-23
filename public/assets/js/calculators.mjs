const finite = (value, label) => {
  if (typeof value === "string" && value.trim() === "") throw new Error(`${label} must be a valid number.`);
  const number = Number(value);
  if (!Number.isFinite(number)) throw new Error(`${label} must be a valid number.`);
  return number;
};

const nonNegative = (value, label) => {
  const number = finite(value, label);
  if (number < 0) throw new Error(`${label} cannot be negative.`);
  return number;
};

const percentage = (value, label, { allowHundred = true } = {}) => {
  const number = nonNegative(value, label);
  if (number > 100 || (!allowHundred && number >= 100)) {
    throw new Error(`${label} must be ${allowHundred ? "100% or less" : "less than 100%"}.`);
  }
  return number / 100;
};

export function calculateHourlyRate({ takeHome, expenses, taxRate = 0, workingWeeks, daysPerWeek, billableHoursPerDay }) {
  const target = nonNegative(takeHome, "Desired annual take-home");
  const annualExpenses = nonNegative(expenses, "Annual business expenses");
  const tax = percentage(taxRate, "Estimated tax rate", { allowHundred: false });
  const weeks = finite(workingWeeks, "Working weeks per year");
  const days = finite(daysPerWeek, "Working days per week");
  const billablePerDay = finite(billableHoursPerDay, "Billable hours per day");
  if (weeks < 1 || weeks > 52) throw new Error("Working weeks must be between 1 and 52.");
  if (days < 1 || days > 7) throw new Error("Working days must be between 1 and 7.");
  if (billablePerDay <= 0 || billablePerDay > 24) throw new Error("Billable hours per day must be greater than 0 and no more than 24.");
  const annualBillableHours = weeks * days * billablePerDay;
  const requiredAnnualRevenue = annualExpenses + target / (1 - tax);
  return { annualBillableHours, requiredAnnualRevenue, suggestedHourlyRate: requiredAnnualRevenue / annualBillableHours, incomeGrossUp: target / (1 - tax) - target, taxRate: tax * 100 };
}

export function calculateProjectPrice({ baseHours, revisionHours = 0, hourlyRate, contingencyRate = 0, rushRate = 0, expenses = 0 }) {
  const base = nonNegative(baseHours, "Base work hours");
  const revisions = nonNegative(revisionHours, "Revision hours");
  const rate = nonNegative(hourlyRate, "Hourly rate");
  if (base + revisions <= 0) throw new Error("Enter at least one hour of project work.");
  const contingency = percentage(contingencyRate, "Contingency", { allowHundred: true });
  const rush = percentage(rushRate, "Rush adjustment", { allowHundred: true });
  const additionalExpenses = nonNegative(expenses, "Additional expenses");
  const laborSubtotal = (base + revisions) * rate;
  const adjustedLabor = laborSubtotal * (1 + contingency) * (1 + rush);
  return { laborSubtotal, adjustedLabor, contingencyAmount: adjustedLabor - laborSubtotal, additionalExpenses, estimatedQuote: adjustedLabor + additionalExpenses };
}

export function calculateIncome({ grossRevenue, platformRate = 0, platformFixed = 0, processingRate = 0, processingFixed = 0, expenses = 0, taxRate = 0 }) {
  const gross = nonNegative(grossRevenue, "Gross revenue");
  const platformPercent = percentage(platformRate, "Platform fee rate");
  const platformAmount = nonNegative(platformFixed, "Platform fee amount");
  const processingPercent = percentage(processingRate, "Processing fee rate");
  const processingAmount = nonNegative(processingFixed, "Processing fee amount");
  const businessExpenses = nonNegative(expenses, "Business expenses");
  const taxPercent = percentage(taxRate, "Estimated tax rate", { allowHundred: false });
  const platformFee = gross * platformPercent + platformAmount;
  const processingFee = gross * processingPercent + processingAmount;
  const fees = platformFee + processingFee;
  const netResultBeforeTax = gross - fees - businessExpenses;
  const estimatedTaxableProfit = Math.max(0, netResultBeforeTax);
  const estimatedOperatingLoss = Math.max(0, -netResultBeforeTax);
  const estimatedTax = estimatedTaxableProfit * taxPercent;
  return { grossRevenue: gross, platformFee, processingFee, fees, businessExpenses, netResultBeforeTax, estimatedTaxableProfit, estimatedOperatingLoss, estimatedTax, estimatedTakeHome: netResultBeforeTax - estimatedTax };
}

export function calculatePlatformFee({ grossAmount, feeRate, fixedFee = 0 }) {
  const gross = nonNegative(grossAmount, "Gross amount");
  const rate = percentage(feeRate, "Contract fee rate");
  const fixed = nonNegative(fixedFee, "Fixed fee");
  const feeAmount = gross * rate + fixed;
  return { grossAmount: gross, feeRate: rate * 100, fixedFee: fixed, feeAmount, amountAfterFee: gross - feeAmount };
}

export function calculateRetainer({ includedHours, hourlyRate, expectedHours = null, reservedHours = null, discountRate = 0, premiumRate = 0 }) {
  const hours = finite(includedHours, "Included hours");
  if (hours <= 0) throw new Error("Included hours must be greater than 0.");
  const rate = nonNegative(hourlyRate, "Hourly-equivalent rate");
  const discount = percentage(discountRate, "Discount", { allowHundred: false });
  const premium = percentage(premiumRate, "Premium", { allowHundred: true });
  const expected = expectedHours === null || expectedHours === "" ? null : nonNegative(expectedHours, "Expected hours");
  const reserved = reservedHours === null || reservedHours === "" ? null : nonNegative(reservedHours, "Reserved capacity");
  if (expected !== null && expected <= 0) throw new Error("Expected hours must be greater than 0 when provided.");
  const baseline = hours * rate;
  const monthlyEstimate = baseline * (1 + premium - discount);
  if (monthlyEstimate < 0) throw new Error("The adjustment would create a negative retainer.");
  return { baseline, monthlyEstimate, includedHours: hours, hourlyRate: rate, effectiveRateByIncludedHours: monthlyEstimate / hours, expectedHours: expected, effectiveRateByExpectedHours: expected ? monthlyEstimate / expected : null, reservedHours: reserved, discountRate: discount * 100, premiumRate: premium * 100 };
}

export function calculateQuote(items) {
  if (!Array.isArray(items) || items.length === 0) throw new Error("Add at least one line item.");
  const roundMoney = (amount) => Math.round((amount + Number.EPSILON) * 100) / 100;
  const normalized = items.map((item, index) => {
    const description = String(item.description ?? "").trim();
    if (!description) throw new Error(`Add a description for line ${index + 1}.`);
    const quantity = finite(item.quantity, `Quantity on line ${index + 1}`);
    const unitPrice = nonNegative(item.unitPrice, `Unit price on line ${index + 1}`);
    if (quantity <= 0) throw new Error(`Quantity on line ${index + 1} must be greater than 0.`);
    return { description, quantity, unitPrice, lineTotal: roundMoney(quantity * unitPrice) };
  });
  return { items: normalized, total: roundMoney(normalized.reduce((sum, item) => sum + item.lineTotal, 0)) };
}
