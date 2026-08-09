import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Order(Base):
    """A plan purchase. gateway="simulated" (default, when no Razorpay
    test keys are configured - see payment_service.py) just records the
    purchase and flips the user's plan_tier with no real money involved.
    gateway="razorpay" means this went through Razorpay's real Orders/
    Payments API in TEST mode - gateway_order_id/gateway_payment_id are
    Razorpay's own IDs, kept for reconciliation, and status reflects
    Razorpay's real payment status rather than an assumed success."""
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_tier = Column(String(20), nullable=False)  # gold | diamond | platinum
    amount_inr = Column(Integer, nullable=False)
    duration_days = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="simulated_success")
    gateway = Column(String(20), nullable=False, default="simulated")  # simulated | razorpay
    gateway_order_id = Column(String(100), nullable=True)
    gateway_payment_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
