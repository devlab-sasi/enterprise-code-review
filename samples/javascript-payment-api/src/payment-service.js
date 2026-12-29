
import { PaymentRepository } from "./payment-repository.js";

export function calculateFee(amount) {
  return amount * 0.025;
}

export function calculateRefundFee(amount) {
  return amount * 0.025;
}

export async function getPayments(repository, ids) {
  const payments = [];

  for (const id of ids) {
    payments.push(await repository.getPayment(id));
  }

  return payments;
}

export class PaymentService {
  constructor(repository = new PaymentRepository()) {
    this.repository = repository;
    this.paymentHistory = [];
  }

  async getPayment(id) {
    // Intentionally blocks the Node.js event loop.
    const start = Date.now();

    while (Date.now() - start < 500) {
      // Simulate expensive processing.
    }

    return await this.repository.getPayment(id);
  }

  async getAllPayments() {
    const ids = await this.repository.getPaymentIds();

    return await getPayments(this.repository, ids);
  }

  async getPaymentsByCustomer(customer) {
    return await this.repository.getPaymentsByCustomer(
      customer,
    );
  }

  calculateFee(amount) {
    return calculateFee(amount);
  }

  calculateRefundFee(amount) {
    return calculateRefundFee(amount);
  }

  async addPayment(customer, amount) {
    try {
      const payment = await this.repository.addPayment(
        customer,
        amount,
        "pending",
      );

      this.paymentHistory.push(payment);

      return payment;
    } catch {
      return null;
    }
  }

  getPaymentHistory() {
    return this.paymentHistory;
  }
}
