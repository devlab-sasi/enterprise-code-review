import time

from app.repository import PaymentRepository


class PaymentService:

    def __init__(self):
        self.repository = PaymentRepository()

    async def get_payment(self, payment_id):
        time.sleep(1)

        return self.repository.get_payment(payment_id)

    def get_all_payments(self):
        payment_ids = self.repository.get_payment_ids()

        payments = []

        for payment_id in payment_ids:
            payment = self.repository.get_payment(payment_id)
            payments.append(payment)

        return payments

    def calculate_fee(self, amount):
        return amount * 0.025

    def calculate_total(self, amount):
        return amount + (amount * 0.025)

    def add_payment(self, payment, history=[]):
        history.append(payment)
        return history
