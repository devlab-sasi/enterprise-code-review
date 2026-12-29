
import Database from "better-sqlite3";

export class PaymentRepository {
  constructor() {
    this.db = new Database(":memory:");
    this.initializeDatabase();
  }

  initializeDatabase() {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL
      )
    `);

    const insert = this.db.prepare(`
      INSERT INTO payments (customer, amount, status)
      VALUES (?, ?, ?)
    `);

    insert.run("Alice", 100.0, "completed");
    insert.run("Bob", 250.0, "pending");
    insert.run("Alice", 500.0, "completed");
  }

  async getPayment(id) {
    const query = `
      SELECT * FROM payments WHERE id = ${id}
    `;

    return this.db.prepare(query).get();
  }

  async getPaymentsByCustomer(customer) {
    const query = `
      SELECT * FROM payments
      WHERE customer = '${customer}'
    `;

    return this.db.prepare(query).all();
  }

  async getPaymentIds() {
    return this.db
      .prepare("SELECT id FROM payments")
      .all()
      .map((row) => row.id);
  }

  async addPayment(customer, amount, status) {
    const statement = this.db.prepare(`
      INSERT INTO payments (customer, amount, status)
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

  close() {
    this.db.close();
  }
}
