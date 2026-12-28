// All the maths for WorkWorth lives here, as plain functions with no DOM
// access, so the tests can import them directly. If a formula on a page
// ever disagrees with the code, the page is wrong -- fix the page.
//
// Inputs arrive as strings from form fields half the time, hence the
// little validators below. They throw with messages meant for humans,
// because the UI shows them as-is.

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

export function calculateHourlyRate({ takeHome, expenses, taxRate = 0, workingWeeks, daysPerWeek, billableHoursPerDay, benefits = 0, profitMarginRate = 0 }) {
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
  const annualBenefits = nonNegative(benefits, "Annual benefits cost");
  const margin = percentage(profitMarginRate, "Profit margin", { allowHundred: false });
  // Gross up twice: once so tax doesn't eat the take-home target, once
  // so the profit margin survives. Order matters less than not
  // forgetting either, which is the usual mistake.
  const requiredAnnualRevenue = (annualExpenses + annualBenefits + target / (1 - tax)) / (1 - margin);
  return { annualBillableHours, requiredAnnualRevenue, suggestedHourlyRate: requiredAnnualRevenue / annualBillableHours, incomeGrossUp: target / (1 - tax) - target, taxRate: tax * 100, benefits: annualBenefits, profitMarginRate: margin * 100, dayRate: requiredAnnualRevenue / annualBillableHours * billablePerDay, monthlyRevenue: requiredAnnualRevenue / 12 };
}

export function calculateProjectPrice({ baseHours, revisionHours = 0, hourlyRate, contingencyRate = 0, rushRate = 0, expenses = 0, discountRate = 0, taxRate = 0, depositRate = 0 }) {
  const base = nonNegative(baseHours, "Base work hours");
  const revisions = nonNegative(revisionHours, "Revision hours");
  const rate = nonNegative(hourlyRate, "Hourly rate");
  if (base + revisions <= 0) throw new Error("Enter at least one hour of project work.");
  const contingency = percentage(contingencyRate, "Contingency", { allowHundred: true });
  const rush = percentage(rushRate, "Rush adjustment", { allowHundred: true });
  const additionalExpenses = nonNegative(expenses, "Additional expenses");
  const laborSubtotal = (base + revisions) * rate;
  const adjustedLabor = laborSubtotal * (1 + contingency) * (1 + rush);
  const subtotal = adjustedLabor + additionalExpenses;
  const discount = subtotal * percentage(discountRate, "Discount");
  const taxable = subtotal - discount;
  const taxAmount = taxable * percentage(taxRate, "Tax / VAT rate");
  const estimatedQuote = taxable + taxAmount;
  const deposit = estimatedQuote * percentage(depositRate, "Deposit");
  return { laborSubtotal, adjustedLabor, contingencyAmount: adjustedLabor - laborSubtotal, additionalExpenses, subtotal, discountAmount: discount, taxAmount, estimatedQuote, depositAmount: deposit, balanceDue: estimatedQuote - deposit, // Labour only. Counting expenses or VAT as hourly income flatters
    // the rate and hides bad projects, so they stay out of this number.
    effectiveHourlyRate: (adjustedLabor * (1 - percentage(discountRate, "Discount"))) / (base + revisions) };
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

export function calculateRetainer({ includedHours, hourlyRate, expectedHours = null, reservedHours = null, discountRate = 0, premiumRate = 0, overageHours = 0, overageRate = null }) {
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
  const extraHours = nonNegative(overageHours, "Overage hours");
  const extraRate = overageRate === null || overageRate === "" ? rate : nonNegative(overageRate, "Overage rate");
  const overageAmount = extraHours * extraRate;
  return { baseline, monthlyEstimate, overageHours: extraHours, overageRate: extraRate, overageAmount, totalWithOverage: monthlyEstimate + overageAmount, annualValue: monthlyEstimate * 12, includedHours: hours, hourlyRate: rate, effectiveRateByIncludedHours: monthlyEstimate / hours, expectedHours: expected, effectiveRateByExpectedHours: expected ? monthlyEstimate / expected : null, reservedHours: reserved, discountRate: discount * 100, premiumRate: premium * 100 };
}

export function calculateQuote(items, { discountRate = 0, taxRate = 0, amountPaid = 0 } = {}) {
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
  const subtotal = roundMoney(normalized.reduce((sum, item) => sum + item.lineTotal, 0));
  const discountAmount = roundMoney(subtotal * percentage(discountRate, "Discount"));
  const taxAmount = roundMoney((subtotal - discountAmount) * percentage(taxRate, "Tax / VAT rate"));
  const total = roundMoney(subtotal - discountAmount + taxAmount);
  const paid = roundMoney(nonNegative(amountPaid, "Amount already paid"));
  return { items: normalized, subtotal, discountAmount, taxAmount, total, amountPaid: paid, balanceDue: roundMoney(total - paid) };
}

export function grossUpFee({ desiredNet, feeRate, fixedFee = 0 }) {
  const net = nonNegative(desiredNet, "Amount you want to keep");
  const rate = percentage(feeRate, "Fee rate", { allowHundred: false });
  const fixed = nonNegative(fixedFee, "Fixed fee");
  const chargeAmount = (net + fixed) / (1 - rate);
  return { desiredNet: net, feeRate: rate * 100, fixedFee: fixed, chargeAmount, feeAmount: chargeAmount - net };
}

export function comparePlatformFees({ amount, channels }) {
  const gross = nonNegative(amount, "Amount");
  if (!Array.isArray(channels) || channels.length === 0) throw new Error("Add at least one channel to compare.");
  const rows = channels.map((channel) => {
    const name = String(channel.name ?? "").trim();
    if (!name) throw new Error("Each channel needs a name.");
    const rate = percentage(channel.rate, `${name} fee rate`);
    const fixed = nonNegative(channel.fixed ?? 0, `${name} fixed fee`);
    const fee = gross * rate + fixed;
    return { name, rate: rate * 100, fixed, fee, net: gross - fee };
  });
  const cheapest = rows.reduce((best, row) => (row.fee < best.fee ? row : best), rows[0]);
  return { amount: gross, rows, cheapestName: cheapest.name, cheapestFee: cheapest.fee };
}

export function calculateDayRate({ hourlyRate, hoursPerDay, daysPerWeek, workingWeeks, utilizationRate = 100 }) {
  const rate = nonNegative(hourlyRate, "Hourly rate");
  const hours = finite(hoursPerDay, "Hours per day");
  const days = finite(daysPerWeek, "Days per week");
  const weeks = finite(workingWeeks, "Working weeks per year");
  if (hours <= 0 || hours > 24) throw new Error("Hours per day must be greater than 0 and no more than 24.");
  if (days < 1 || days > 7) throw new Error("Days per week must be between 1 and 7.");
  if (weeks < 1 || weeks > 52) throw new Error("Working weeks must be between 1 and 52.");
  const utilization = percentage(utilizationRate, "Billable utilization");
  const dayRate = rate * hours;
  const weeklyRate = dayRate * days;
  const annualGross = weeklyRate * weeks;
  return {
    dayRate, weeklyRate,
    monthlyAverage: (annualGross * utilization) / 12,
    monthlyAtFullCapacity: annualGross / 12,
    annualGross,
    annualBillableHours: hours * days * weeks * utilization,
    annualAtUtilization: annualGross * utilization,
    utilizationRate: utilization * 100,
  };
}

export function calculateRateRaise({ currentRate, increaseRate = 0, targetRate = null, hoursPerMonth = 0 }) {
  const current = finite(currentRate, "Current rate");
  if (current <= 0) throw new Error("Current rate must be greater than 0.");
  const hours = nonNegative(hoursPerMonth, "Billable hours per month");
  let next;
  if (targetRate !== null && targetRate !== "" && Number(targetRate) > 0) {
    next = finite(targetRate, "Target rate");
  } else {
    next = current * (1 + percentage(increaseRate, "Rate increase") );
  }
  const difference = next - current;
  return {
    currentRate: current, newRate: next, difference,
    increasePercent: (difference / current) * 100,
    extraPerMonth: difference * hours,
    extraPerYear: difference * hours * 12,
    hoursPerMonth: hours,
    // The reassuring number: how much work you can afford to lose
    // after the raise before you're worse off than today.
    maxWorkLossRate: next > current ? (1 - current / next) * 100 : 0,
  };
}

export function calculateTaxSetAside({ paymentAmount, paymentsPerMonth = 1, taxRate, expenseRate = 0 }) {
  const payment = nonNegative(paymentAmount, "Payment amount");
  const payments = finite(paymentsPerMonth, "Payments per month");
  if (payments <= 0) throw new Error("Payments per month must be greater than 0.");
  const tax = percentage(taxRate, "Tax set-aside rate", { allowHundred: false });
  const expenses = percentage(expenseRate, "Expense reserve rate", { allowHundred: false });
  if (tax + expenses >= 1) throw new Error("Tax and expense reserves together must be less than 100%.");
  const expenseReservePerPayment = payment * expenses;
  // Tax is charged on profit, not on the whole payment. Applying it
  // to the gross amount over-reserves whenever expenses are real.
  const setAsidePerPayment = (payment - expenseReservePerPayment) * tax;
  return {
    setAsidePerPayment, expenseReservePerPayment,
    spendablePerPayment: payment - setAsidePerPayment - expenseReservePerPayment,
    setAsidePerMonth: setAsidePerPayment * payments,
    setAsidePerQuarter: setAsidePerPayment * payments * 3,
    setAsidePerYear: setAsidePerPayment * payments * 12,
    taxRate: tax * 100, expenseRate: expenses * 100,
  };
}

export function calculateLateFee({ invoiceAmount, monthlyRate = 0, daysLate, flatFee = 0, graceDays = 0 }) {
  const amount = nonNegative(invoiceAmount, "Invoice amount");
  const rate = percentage(monthlyRate, "Monthly late-fee rate");
  const late = nonNegative(daysLate, "Days late");
  const grace = nonNegative(graceDays, "Grace period days");
  const flat = nonNegative(flatFee, "Flat late fee");
  const chargeableDays = Math.max(0, late - grace);
  // Monthly rate, pro-rated by day. Contracts almost always quote
  // late fees per month (1-1.5%), so the input matches the contract.
  const interest = amount * rate * (chargeableDays / 30);
  const fee = chargeableDays > 0 ? interest + flat : 0;
  return { invoiceAmount: amount, chargeableDays, interest, flatFee: chargeableDays > 0 ? flat : 0, lateFee: fee, totalDue: amount + fee };
}

export function calculateBillableHours(entries, { hourlyRate = 0, roundingMinutes = 0 } = {}) {
  if (!Array.isArray(entries) || entries.length === 0) throw new Error("Add at least one time entry.");
  const rate = nonNegative(hourlyRate, "Hourly rate");
  const rounding = nonNegative(roundingMinutes, "Rounding increment");
  const roundHours = (hours) => {
    if (!rounding) return hours;
    const increment = rounding / 60;
    return Math.ceil(hours / increment - 1e-9) * increment;
  };
  let billable = 0, nonBillable = 0, roundedBillable = 0;
  const rows = entries.map((entry, index) => {
    const description = String(entry.description ?? "").trim() || `Entry ${index + 1}`;
    const hours = finite(entry.hours, `Hours on entry ${index + 1}`);
    if (hours < 0) throw new Error(`Hours on entry ${index + 1} cannot be negative.`);
    const isBillable = entry.billable !== false;
    const rounded = isBillable ? roundHours(hours) : hours;
    if (isBillable) { billable += hours; roundedBillable += rounded; } else { nonBillable += hours; }
    return { description, hours, billable: isBillable, roundedHours: rounded, amount: isBillable ? rounded * rate : 0 };
  });
  const total = billable + nonBillable;
  return {
    rows, billableHours: billable, nonBillableHours: nonBillable, totalHours: total,
    roundedBillableHours: roundedBillable,
    roundingAddedHours: roundedBillable - billable,
    billableShare: total > 0 ? (billable / total) * 100 : 0,
    amountToBill: roundedBillable * rate,
    effectiveRate: total > 0 ? (roundedBillable * rate) / total : 0,
  };
}
