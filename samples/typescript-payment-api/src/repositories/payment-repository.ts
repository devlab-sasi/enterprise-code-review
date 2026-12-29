
import Database from "better-sqlite3";

import type {
  Payment,
  PaymentStatus,
  PaymentRepositoryContract,
} from "../models/payment.js";

export class PaymentRepository
  implements PaymentRepositoryContract
{
  private db: Database.Database;

  constructor() {
    this.db = new Database(":memory:");

    this.initializeDatabase();
  }

  private initializeDatabase(): void {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL
      )
    `);

    const insert = this.db.prepare(`
      INSERT INTO payments (
        customer,
        amount,
        status
      )
      VALUES (?, ?, ?)
    `);

    insert.run("Alice", 100, "completed");
    insert.run("Bob", 250, "pending");
    insert.run("Alice", 500, "completed");
  }

  async getPayment(
    id: number,
  ): Promise<Payment | undefined> {
    const query = `
      SELECT * FROM payments
      WHERE id = ${id}
    `;

    return this.db.prepare(query).get() as
      | Payment
      | undefined;
  }

  async getPaymentsByCustomer(
    customer: string,
  ): Promise<Payment[]> {
    const query = `
      SELECT * FROM payments
      WHERE customer = '${customer}'
    `;

    return this.db.prepare(query).all() as Payment[];
  }

  async getPaymentIds(): Promise<number[]> {
    const rows = this.db
      .prepare("SELECT id FROM payments")
      .all() as { id: number }[];

    return rows.map((row) => row.id);
  }

  async addPayment(
    customer: string,
    amount: number,
    status: PaymentStatus,
  ): Promise<Payment> {
    const statement = this.db.prepare(`
      INSERT INTO payments (
        customer,
        amount,
        status
      )
      VALUES (?, ?, ?)
    `);

    const result = statement.run(
      customer,
      amount,
      status,
    );

    return {
      id: Number(result.lastInsertRowid),
      customer,
      amount,
      status,
    };
  }

  close(): void {
    this.db.close();
  }
}
