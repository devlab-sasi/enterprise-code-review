from fastapi import FastAPI

from app.payment_service import PaymentService

app = FastAPI()

service = PaymentService()

API_KEY = "dummy-test-key-not-a-real-secret"


@app.get("/payments")
def get_payments():
    return service.get_all_payments()


@app.get("/payments/{payment_id}")
async def get_payment(payment_id: int):
    return await service.get_payment(payment_id)


@app.get("/customers/{customer}/payments")
def get_customer_payments(customer: str):
    return service.repository.get_by_customer(customer)
