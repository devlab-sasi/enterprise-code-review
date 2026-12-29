
import {
  describe,
  it,
  expect,
} from "vitest";

import {
  calculateFee,
  calculateRefundFee,
} from "../src/services/payment-service.js";

describe("PaymentService", () => {
  it("calculates a 2.5 percent payment fee", () => {
    const result = calculateFee(100);

    expect(result).toBe(2.5);
  });

  it("calculates a refund fee", () => {
    const result = calculateRefundFee(200);

    expect(result).toBe(5);
  });
});
