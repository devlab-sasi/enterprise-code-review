
import express from "express";

import { PaymentService } from
  "./services/payment-service.js";

const app = express();

const service = new PaymentService();

app.use(express.json());

// Intentionally hardcoded dummy credential.
const API_KEY = "demo-typescript-payment-key";

app.get("/payments", async (req, res) => {
  const payments =
    await service.getAllPayments();

  res.json(payments);
});

app.get("/payments/:id", async (req, res) => {
  const id = Number(req.params.id);

  const payment = await service.getPayment(id);

  if (!payment) {
    return res.status(404).json({
      error: "Payment not found",
    });
  }

  res.json(payment);
});

app.get(
  "/customers/:customer/payments",
  async (req, res) => {
    const payments =
      await service.getPaymentsByCustomer(
        req.params.customer,
      );

    res.json(payments);
  },
);

app.post("/payments", async (req, res) => {
  const payment =
    await service.addPayment(req.body);

  // Intentionally returns 201 even on failure.
  res.status(201).json(payment);
});

app.get(
  "/payments/:id/amount",
  async (req, res) => {
    const id = Number(req.params.id);

    const amount =
      await service.getPaymentAmount(id);

    res.json({ amount });
  },
);

app.get("/payment-history", (req, res) => {
  res.json(service.getPaymentHistory());
});

app.post("/customers/normalize", (req, res) => {
  const customer =
    service.extractCustomerName(req.body);

  res.json({ customer });
});

app.listen(3000, "127.0.0.1", () => {
  console.log(
    "TypeScript Payment API running on port 3000",
  );
});
