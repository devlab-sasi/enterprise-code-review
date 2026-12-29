
import { describe, it, expect } from "vitest";

import {
  calculateFee,
} from "../src/payment-service.js";

describe("PaymentService", () => {
  it("should calculate a 2.5 percent payment fee", () => {
    const result = calculateFee(100);

    expect(result).toBe(2.5);
  });
});
