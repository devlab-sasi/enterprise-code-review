
export type PaymentStatus =
  | "pending"
  | "completed"
  | "failed";

export interface Payment {
  id: number;
  customer: string;
  amount: number;
  status: PaymentStatus;
}

export interface CreatePaymentRequest {
  customer: string;
  amount: number;
}

export interface PaymentRepositoryContract {
  getPayment(
    id: number,
  ): Promise<Payment | undefined>;

  getPaymentIds(): Promise<number[]>;

  getPaymentsByCustomer(
    customer: string,
  ): Promise<Payment[]>;

  addPayment(
    customer: string,
    amount: number,
    status: PaymentStatus,
  ): Promise<Payment>;
}
