import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Order(Base):
    """A plan purchase. SIMULATED - see payment_service.py: there is no
    real payment gateway wired in, this just records the "purchase" and
    flips the user's plan_tier. Kept as a real, permanent table (not just
    an in-memory flag flip) so the checkout flow, order history, and admin
    view all behave like they would against a real gateway - swapping in
    Razorpay/Stripe later only means replacing payment_service.charge(),
    not this model or the endpoints around it."""
    __tablename__ = "orders"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    plan_tier = Column(String(20), nullable=False)  # gold | diamond | platinum
    amount_inr = Column(Integer, nullable=False)
    duration_days = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="simulated_success")  # this app never charges a real card
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
