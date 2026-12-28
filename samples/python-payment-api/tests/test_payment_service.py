from app.payment_service import PaymentService


def test_calculate_fee():
    service = PaymentService()

    result = service.calculate_fee(100)

    assert result == 2.5
