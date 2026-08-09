import secrets
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.models.otp_models import OTPCode, OTPPurpose
from app.models.user_models import User
from app.services import email_service, sms_service

MAX_ATTEMPTS = 5


class OTPError(Exception):
    pass


def _generate_code() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def _expiry_minutes(purpose: OTPPurpose) -> int:
    return settings.OTP_EXPIRE_MINUTES if purpose != OTPPurpose.RESET_PASSWORD else settings.PASSWORD_RESET_EXPIRE_MINUTES


def issue_code(db: Session, user: User, purpose: OTPPurpose) -> None:
    """Invalidate any outstanding codes of this purpose, issue a fresh
    one, and send it (email or SMS depending on purpose). Always sends -
    callers don't get to observe whether the address/number exists, so
    this can't be used to enumerate accounts (see routes_auth.forgot_password)."""
    db.query(OTPCode).filter(
        OTPCode.user_id == user.id, OTPCode.purpose == purpose, OTPCode.used.is_(False),
    ).update({"used": True})

    code = _generate_code()
    entry = OTPCode(
        user_id=user.id, purpose=purpose, code_hash=hash_password(code),
        expires_at=datetime.utcnow() + timedelta(minutes=_expiry_minutes(purpose)),
    )
    db.add(entry)
    db.commit()

    if purpose == OTPPurpose.VERIFY_PHONE:
        sms_service.send_sms(user.phone, f"Your Telugu Matrimony verification code is {code}. Expires in {settings.OTP_EXPIRE_MINUTES} minutes.")
        return

    if purpose == OTPPurpose.VERIFY_EMAIL:
        subject = "Verify your Telugu Matrimony account"
        body = f"Your verification code is {code}. It expires in {settings.OTP_EXPIRE_MINUTES} minutes."
    else:
        subject = "Reset your Telugu Matrimony password"
        body = f"Your password reset code is {code}. It expires in {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutes."
    email_service.send_email(user.email, subject, body)


def verify_code(db: Session, user: User, purpose: OTPPurpose, code: str) -> None:
    entry = (
        db.query(OTPCode)
        .filter(OTPCode.user_id == user.id, OTPCode.purpose == purpose, OTPCode.used.is_(False))
        .order_by(OTPCode.created_at.desc())
        .first()
    )
    if entry is None:
        raise OTPError("No active code - request a new one.")
    if entry.expires_at < datetime.utcnow():
        raise OTPError("Code expired - request a new one.")
    if entry.attempt_count >= MAX_ATTEMPTS:
        entry.used = True
        db.commit()
        raise OTPError("Too many incorrect attempts - request a new one.")

    if not verify_password(code, entry.code_hash):
        entry.attempt_count += 1
        db.commit()
        raise OTPError("Incorrect code.")

    entry.used = True
    db.commit()
