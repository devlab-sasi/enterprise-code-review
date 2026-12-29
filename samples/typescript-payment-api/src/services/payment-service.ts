
import { PaymentRepository } from
  "../repositories/payment-repository.js";

import type {
  Payment,
  CreatePaymentRequest,
  PaymentRepositoryContract,
} from "../models/payment.js";

export function calculateFee(
  amount: number,
): number {
  return amount * 0.025;
}

export function calculateRefundFee(
  amount: number,
): number {
  return amount * 0.025;
}

export function parsePayment(
  requestBody: unknown,
): CreatePaymentRequest {
  // Intentional unsafe type assertion.
  return requestBody as CreatePaymentRequest;
}

export class PaymentService {
  private repository: PaymentRepositoryContract;

  private paymentHistory: Payment[] = [];

  constructor(
    repository: PaymentRepositoryContract =
      new PaymentRepository(),
  ) {
    this.repository = repository;
  }

  async getPayment(
    id: number,
  ): Promise<Payment | undefined> {
    const start = Date.now();

    // Intentionally blocks the Node.js event loop.
    while (Date.now() - start < 500) {
      // Simulate expensive processing.
    }

    return await this.repository.getPayment(id);
  }

  async getAllPayments(): Promise<Payment[]> {
    const ids =
      await this.repository.getPaymentIds();

    const payments: Payment[] = [];

    for (const id of ids) {
      const payment =
        await this.repository.getPayment(id);

      // Intentional non-null assertion.
      payments.push(payment!);
    }

    return payments;
  }

  async getPaymentsByCustomer(
    customer: string,
  ): Promise<Payment[]> {
    return await this.repository
      .getPaymentsByCustomer(customer);
  }

  calculateFee(amount: number): number {
    return calculateFee(amount);
  }

  calculateRefundFee(amount: number): number {
    return calculateRefundFee(amount);
  }

  async addPayment(
    requestBody: unknown,
  ): Promise<Payment | null> {
    try {
      const request = parsePayment(requestBody);

      const payment =
        await this.repository.addPayment(
          request.customer,
          request.amount,
          "pending",
        );

      this.paymentHistory.push(payment);

      return payment;
    } catch {
      // Intentionally swallows the exception.
      return null;
    }
  }

  getPaymentHistory(): Payment[] {
    return this.paymentHistory;
  }

  extractCustomerName(data: any): string {
    // Intentional bypass of type safety.
    return data.customer.toUpperCase();
  }

  async getPaymentAmount(
    id: number,
  ): Promise<number> {
    const payment =
      await this.repository.getPayment(id);

    // Unsafe assumption that the payment exists.
    return payment!.amount;
  }
}
