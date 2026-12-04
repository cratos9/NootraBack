import uuid

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.SubscriptionService.models.payment_method import PaymentMethod


@dataclass
class MockPaymentResult:
    success: bool
    transaction_id: str
    message: str


class MockPaymentProvider:

    @staticmethod
    def charge(
        payment_method: PaymentMethod,
        amount: Decimal,
        currency: str = "MXN"
    ) -> MockPaymentResult:

        transaction_id = f"mock_{uuid.uuid4().hex}"

        if not payment_method.is_active:
            return MockPaymentResult(
                success=False,
                transaction_id=transaction_id,
                message="Payment method is inactive"
            )

        now = datetime.now()

        if (
            payment_method.expiration_year < now.year
            or (
                payment_method.expiration_year == now.year
                and payment_method.expiration_month < now.month
            )
        ):
            return MockPaymentResult(
                success=False,
                transaction_id=transaction_id,
                message="Payment method has expired"
            )

        if amount < 0:
            return MockPaymentResult(
                success=False,
                transaction_id=transaction_id,
                message="Invalid payment amount"
            )

        # Test card ending in 0002 simulates a declined payment.
        if payment_method.last_four == "0002":
            return MockPaymentResult(
                success=False,
                transaction_id=transaction_id,
                message="Payment declined by mock provider"
            )

        return MockPaymentResult(
            success=True,
            transaction_id=transaction_id,
            message=f"Simulated payment of {amount} {currency} approved"
        )
