import secrets
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


def _new_referral_code() -> str:
    return secrets.token_hex(4).upper()


class User(Base):
    """Login identity only - every matrimony-specific detail (name,
    family, horoscope, preferences...) lives on the 1:1 Profile so this
    table stays a stable, narrow auth record independent of how much the
    profile schema grows."""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)
    phone_verified = Column(Boolean, default=False, nullable=False)
    is_premium = Column(Boolean, default=False, nullable=False)
    premium_since = Column(DateTime, nullable=True)
    # free | gold | diamond | platinum - see app/core/choices.py PLAN_TIERS
    plan_tier = Column(String(20), default="free", nullable=False)
    plan_expires_at = Column(DateTime, nullable=True)
    terms_accepted_at = Column(DateTime, nullable=True)

    # Wallet of paid-plan perks - topped up (not reset) on every purchase,
    # see payment_service._activate_plan. Free members always have 0 here
    # and are blocked from spending regardless (see routes_profiles.py,
    # message_service.py) - is_premium gates *whether* they can spend at
    # all, these counts gate *how much*.
    phone_reveal_credits = Column(Integer, default=0, nullable=False)
    email_reveal_credits = Column(Integer, default=0, nullable=False)
    message_credits = Column(Integer, default=0, nullable=False)

    referral_code = Column(String(20), unique=True, nullable=False, default=_new_referral_code)
    referred_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
