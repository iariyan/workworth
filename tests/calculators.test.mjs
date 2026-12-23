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
