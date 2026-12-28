import test from "node:test";
import assert from "node:assert/strict";
import { calculateHourlyRate, calculateProjectPrice, calculateIncome, calculatePlatformFee, calculateRetainer, calculateQuote } from "../public/assets/js/calculators.mjs";

test("hourly-rate example produces 1,440 billable hours and $60.4167/hour", () => {
  const result = calculateHourlyRate({ takeHome: 60000, expenses: 12000, taxRate: 20, workingWeeks: 48, daysPerWeek: 5, billableHoursPerDay: 6 });
  assert.equal(result.annualBillableHours, 1440);
  assert.equal(result.requiredAnnualRevenue, 87000);
  assert.ok(Math.abs(result.suggestedHourlyRate - 60.4166666667) < 1e-8);
});

test("hourly-rate calculator rejects full-rate tax, zero billable hours, and impossible weeks", () => {
  assert.throws(() => calculateHourlyRate({ takeHome: 50000, expenses: 0, taxRate: 100, workingWeeks: 48, daysPerWeek: 5, billableHoursPerDay: 6 }), /less than 100%/);
  assert.throws(() => calculateHourlyRate({ takeHome: 50000, expenses: 0, taxRate: 0, workingWeeks: 48, daysPerWeek: 5, billableHoursPerDay: 0 }), /greater than 0/);
  assert.throws(() => calculateHourlyRate({ takeHome: 50000, expenses: 0, taxRate: 0, workingWeeks: 53, daysPerWeek: 5, billableHoursPerDay: 6 }), /between 1 and 52/);
});

test("project estimate applies contingency and rush to labor, then adds expenses", () => {
  const result = calculateProjectPrice({ baseHours: 20, revisionHours: 4, hourlyRate: 80, contingencyRate: 10, rushRate: 15, expenses: 120 });
  assert.equal(result.laborSubtotal, 1920);
  assert.ok(Math.abs(result.adjustedLabor - 2428.8) < 1e-9);
  assert.ok(Math.abs(result.estimatedQuote - 2548.8) < 1e-9);
});

test("project estimate rejects no work", () => {
  assert.throws(() => calculateProjectPrice({ baseHours: 0, revisionHours: 0, hourlyRate: 80 }), /at least one hour/);
});

test("income calculator separates fees, estimated tax, and take-home", () => {
  const result = calculateIncome({ grossRevenue: 10000, platformRate: 8, platformFixed: 0, processingRate: 0, processingFixed: 0, expenses: 2700, taxRate: 20 });
  assert.equal(result.platformFee, 800);
  assert.equal(result.netResultBeforeTax, 6500);
  assert.equal(result.estimatedTaxableProfit, 6500);
  assert.equal(result.estimatedOperatingLoss, 0);
  assert.equal(result.estimatedTax, 1300);
  assert.equal(result.estimatedTakeHome, 5200);
});

test("income calculator shows operating loss instead of hiding it at zero profit", () => {
  const result = calculateIncome({ grossRevenue: 2500, platformRate: 0, platformFixed: 200, processingRate: 0, processingFixed: 0, expenses: 3000, taxRate: 20 });
  assert.equal(result.netResultBeforeTax, -700);
  assert.equal(result.estimatedTaxableProfit, 0);
  assert.equal(result.estimatedOperatingLoss, 700);
  assert.equal(result.estimatedTax, 0);
  assert.equal(result.estimatedTakeHome, -700);
});

test("platform fee calculator requires the user-entered rate and calculates a fee", () => {
  const result = calculatePlatformFee({ grossAmount: 1000, feeRate: 10, fixedFee: 0 });
  assert.equal(result.feeAmount, 100);
  assert.equal(result.amountAfterFee, 900);
  assert.throws(() => calculatePlatformFee({ grossAmount: 1000, feeRate: "", fixedFee: 0 }), /valid number/);
});

test("retainer calculator reports included, expected, and reserved capacity distinctly", () => {
  const result = calculateRetainer({ includedHours: 20, hourlyRate: 100, expectedHours: 18, reservedHours: 22, discountRate: 10, premiumRate: 0 });
  assert.equal(result.monthlyEstimate, 1800);
  assert.equal(result.effectiveRateByIncludedHours, 90);
  assert.equal(result.effectiveRateByExpectedHours, 100);
  assert.equal(result.reservedHours, 22);
});

test("retainer calculator rejects full discount and invalid expected hours", () => {
  assert.throws(() => calculateRetainer({ includedHours: 20, hourlyRate: 100, discountRate: 100 }), /less than 100%/);
  assert.throws(() => calculateRetainer({ includedHours: 20, hourlyRate: 100, expectedHours: 0 }), /greater than 0/);
});

test("quote generator calculates line totals and rejects missing descriptions", () => {
  const result = calculateQuote([{ description: "Design", quantity: 3, unitPrice: 125 }, { description: "Guide", quantity: 2, unitPrice: 80 }]);
  assert.equal(result.items[0].lineTotal, 375);
  assert.equal(result.items[1].lineTotal, 160);
  assert.equal(result.total, 535);
  assert.throws(() => calculateQuote([{ description: "", quantity: 1, unitPrice: 0 }]), /description/);
});

test("quote generator rounds each line to cents before totaling", () => {
  const result = calculateQuote([
    { description: "Half-unit A", quantity: 0.5, unitPrice: 0.01 },
    { description: "Half-unit B", quantity: 0.5, unitPrice: 0.01 }
  ]);
  assert.deepEqual(result.items.map(item => item.lineTotal), [0.01, 0.01]);
  assert.equal(result.total, 0.02);
});

import { grossUpFee, comparePlatformFees, calculateDayRate, calculateRateRaise,
  calculateTaxSetAside, calculateLateFee, calculateBillableHours } from "../public/assets/js/calculators.mjs";

test("hourly rate with benefits and margin stays above the base example", () => {
  const base = calculateHourlyRate({ takeHome: 60000, expenses: 12000, taxRate: 20, workingWeeks: 48, daysPerWeek: 5, billableHoursPerDay: 6 });
  const full = calculateHourlyRate({ takeHome: 60000, expenses: 12000, benefits: 6000, profitMarginRate: 5, taxRate: 20, workingWeeks: 48, daysPerWeek: 5, billableHoursPerDay: 6 });
  assert.ok(full.suggestedHourlyRate > base.suggestedHourlyRate);
  assert.equal(full.benefits, 6000);
});

test("project discount, tax and deposit split", () => {
  const r = calculateProjectPrice({ baseHours: 10, hourlyRate: 100, discountRate: 10, taxRate: 20, depositRate: 50 });
  assert.equal(r.subtotal, 1000);
  assert.equal(r.discountAmount, 100);
  assert.equal(r.taxAmount, 180);
  assert.equal(r.estimatedQuote, 1080);
  assert.equal(r.depositAmount, 540);
  assert.equal(r.balanceDue, 540);
  assert.equal(r.effectiveHourlyRate, 90); // labour only, after discount; tax excluded
});

test("quote discount, tax and balance due", () => {
  const r = calculateQuote([{ description: "Design", quantity: 1, unitPrice: 1000 }],
    { discountRate: 10, taxRate: 10, amountPaid: 400 });
  assert.equal(r.subtotal, 1000);
  assert.equal(r.discountAmount, 100);
  assert.equal(r.taxAmount, 90);
  assert.equal(r.total, 990);
  assert.equal(r.balanceDue, 590);
});

test("retainer overage is billed separately", () => {
  const r = calculateRetainer({ includedHours: 20, hourlyRate: 100, discountRate: 10, overageHours: 3, overageRate: 125 });
  assert.equal(r.monthlyEstimate, 1800);
  assert.equal(r.overageAmount, 375);
  assert.equal(r.totalWithOverage, 2175);
  assert.equal(r.annualValue, 21600);
});

test("gross-up finds the charge that survives the fee", () => {
  const r = grossUpFee({ desiredNet: 900, feeRate: 10 });
  assert.equal(Math.round(r.chargeAmount), 1000);
  assert.equal(Math.round(r.feeAmount), 100);
  assert.throws(() => grossUpFee({ desiredNet: 100, feeRate: 100 }), /less than 100%/);
});

test("platform comparison picks the cheapest channel", () => {
  const r = comparePlatformFees({ amount: 1000, channels: [
    { name: "Fiverr", rate: 20 }, { name: "Stripe", rate: 2.9, fixed: 0.3 },
    { name: "Direct", rate: 0 }] });
  assert.equal(r.cheapestName, "Direct");
  assert.equal(r.rows[0].fee, 200);
  assert.ok(Math.abs(r.rows[1].fee - 29.3) < 1e-9);
});

test("day rate conversion with utilization", () => {
  const r = calculateDayRate({ hourlyRate: 75, hoursPerDay: 6, daysPerWeek: 5, workingWeeks: 46, utilizationRate: 70 });
  assert.equal(r.dayRate, 450);
  assert.equal(r.annualGross, 103500);
  assert.equal(r.annualAtUtilization, 72450);
  assert.equal(r.monthlyAverage, 72450 / 12);
  assert.equal(r.monthlyAtFullCapacity, 103500 / 12);
});

test("rate raise by percent and by target", () => {
  const pct = calculateRateRaise({ currentRate: 80, increaseRate: 10, hoursPerMonth: 80 });
  assert.equal(pct.newRate, 88);
  assert.equal(pct.extraPerYear, 7680);
  assert.ok(Math.abs(pct.maxWorkLossRate - 100 / 11) < 1e-9); // 10% raise: can lose ~9.09% of work
  const target = calculateRateRaise({ currentRate: 80, targetRate: 100, hoursPerMonth: 10 });
  assert.equal(target.increasePercent, 25);
  assert.throws(() => calculateRateRaise({ currentRate: 0, increaseRate: 10 }), /greater than 0/);
});

test("tax set-aside splits a payment", () => {
  const r = calculateTaxSetAside({ paymentAmount: 4000, paymentsPerMonth: 2, taxRate: 25, expenseRate: 10 });
  // tax applies to profit after the 10% expense reserve: (4000-400)*25%
  assert.equal(r.setAsidePerPayment, 900);
  assert.equal(r.spendablePerPayment, 2700);
  assert.equal(r.setAsidePerQuarter, 5400);
  assert.throws(() => calculateTaxSetAside({ paymentAmount: 100, taxRate: 80, expenseRate: 30 }), /less than 100%/);
});

test("late fee respects the grace period", () => {
  const r = calculateLateFee({ invoiceAmount: 2000, monthlyRate: 1.5, daysLate: 20 });
  assert.equal(r.lateFee, 20); // matches the worked example on the page
  assert.equal(r.totalDue, 2020);
  const grace = calculateLateFee({ invoiceAmount: 2500, monthlyRate: 1.5, daysLate: 10, graceDays: 14, flatFee: 25 });
  assert.equal(grace.lateFee, 0);
  assert.equal(grace.totalDue, 2500);
});

test("billable hours rounding and effective rate", () => {
  const r = calculateBillableHours([
    { description: "Client", hours: 18.4, billable: true },
    { description: "Admin", hours: 6, billable: false },
  ], { hourlyRate: 90, roundingMinutes: 15 });
  assert.equal(r.roundedBillableHours, 18.5);
  assert.equal(r.amountToBill, 1665);
  assert.equal(r.nonBillableHours, 6);
  assert.ok(r.effectiveRate < 90);
});
