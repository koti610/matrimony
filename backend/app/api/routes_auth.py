from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.rate_limit import limiter
from app.core.security import hash_password, verify_password, create_access_token
from app.models.otp_models import OTPPurpose
from app.models.user_models import User
from app.schemas.auth_schemas import (
    RegisterIn, LoginIn, TokenOut, UserOut, OTPVerifyIn, ForgotPasswordIn, ResetPasswordIn, UpdatePhoneIn,
    DeleteAccountIn,
)
from app.services import otp_service, captcha_service, storage_service, search_service
from app.services.otp_service import OTPError

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id, email=user.email, phone=user.phone, is_admin=user.is_admin,
        has_profile=user.profile is not None, email_verified=user.email_verified,
        phone_verified=user.phone_verified, is_premium=user.is_premium, plan_tier=user.plan_tier,
        plan_expires_at=user.plan_expires_at, phone_reveal_credits=user.phone_reveal_credits,
        email_reveal_credits=user.email_reveal_credits, message_credits=user.message_credits,
        referral_code=user.referral_code,
    )


@router.get("/captcha")
def get_captcha():
    return captcha_service.generate_challenge()


@router.post("/register", response_model=TokenOut, status_code=201)
@limiter.limit(settings.RATE_LIMIT_REGISTER)
def register(request: Request, payload: RegisterIn, db: Session = Depends(get_db)):
    if not captcha_service.verify(payload.captcha_token, payload.captcha_answer):
        raise HTTPException(422, "Incorrect answer to the verification question - please try again.")
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(409, "An account with this email already exists.")
    if payload.phone and db.query(User).filter(User.phone == payload.phone).first():
        raise HTTPException(409, "An account with this phone number already exists.")

    referrer = None
    if payload.referral_code:
        referrer = db.query(User).filter(User.referral_code == payload.referral_code.strip().upper()).first()

    user = User(
        email=payload.email, phone=payload.phone, password_hash=hash_password(payload.password),
        terms_accepted_at=datetime.utcnow(), referred_by_user_id=referrer.id if referrer else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    otp_service.issue_code(db, user, OTPPurpose.VERIFY_EMAIL)
    token = create_access_token(str(user.id))
    return TokenOut(access_token=token, user=_user_out(user))


@router.post("/login", response_model=TokenOut)
@limiter.limit(settings.RATE_LIMIT_LOGIN)
def login(request: Request, payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect email or password.")
    if not user.is_active:
        raise HTTPException(403, "This account has been disabled.")
    token = create_access_token(str(user.id))
    return TokenOut(access_token=token, user=_user_out(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return _user_out(user)


@router.post("/otp/request", status_code=204)
@limiter.limit(settings.RATE_LIMIT_OTP)
def request_email_otp(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.email_verified:
        raise HTTPException(400, "Email is already verified.")
    otp_service.issue_code(db, user, OTPPurpose.VERIFY_EMAIL)


@router.post("/otp/verify", response_model=UserOut)
def verify_email_otp(payload: OTPVerifyIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        otp_service.verify_code(db, user, OTPPurpose.VERIFY_EMAIL, payload.code)
    except OTPError as exc:
        raise HTTPException(422, str(exc))
    user.email_verified = True
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.put("/phone", response_model=UserOut)
def update_phone(payload: UpdatePhoneIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.query(User).filter(User.phone == payload.phone, User.id != user.id).first():
        raise HTTPException(409, "That phone number is already in use.")
    user.phone = payload.phone
    user.phone_verified = False
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.post("/otp/phone/request", status_code=204)
@limiter.limit(settings.RATE_LIMIT_OTP)
def request_phone_otp(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not user.phone:
        raise HTTPException(422, "Add a phone number first.")
    if user.phone_verified:
        raise HTTPException(400, "Phone is already verified.")
    otp_service.issue_code(db, user, OTPPurpose.VERIFY_PHONE)


@router.post("/otp/phone/verify", response_model=UserOut)
def verify_phone_otp(payload: OTPVerifyIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        otp_service.verify_code(db, user, OTPPurpose.VERIFY_PHONE, payload.code)
    except OTPError as exc:
        raise HTTPException(422, str(exc))
    user.phone_verified = True
    db.commit()
    db.refresh(user)
    return _user_out(user)


@router.delete("/me", status_code=204)
def delete_account(payload: DeleteAccountIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Self-service account deletion (right to erasure). Requires the
    current password as confirmation since this is irreversible. Cleans
    up storage objects and the search index before the DB cascade
    (profiles.user_id, and everything hanging off profiles.id -
    interests, messages, shortlists, blocks, reports, views, calls -
    ondelete=CASCADE) removes every row belonging to this account."""
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Incorrect password.")

    profile = user.profile
    if profile is not None:
        provider = storage_service.get_provider()
        for photo in profile.photos or []:
            provider.delete(photo["url"])
        if profile.verification_document_url:
            provider.delete(profile.verification_document_url)
        search_service.delete_profile_doc(profile.id)

    db.delete(user)
    db.commit()


@router.post("/password/forgot", status_code=204)
@limiter.limit(settings.RATE_LIMIT_OTP)
def forgot_password(request: Request, payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    # Always return 204 whether or not the email exists - a differing
    # response would let this endpoint be used to enumerate accounts.
    if user is not None:
        otp_service.issue_code(db, user, OTPPurpose.RESET_PASSWORD)


@router.post("/password/reset", response_model=TokenOut)
@limiter.limit(settings.RATE_LIMIT_OTP)
def reset_password(request: Request, payload: ResetPasswordIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None:
        raise HTTPException(422, "Incorrect code.")
    try:
        otp_service.verify_code(db, user, OTPPurpose.RESET_PASSWORD, payload.code)
    except OTPError as exc:
        raise HTTPException(422, str(exc))
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    db.refresh(user)
    token = create_access_token(str(user.id))
    return TokenOut(access_token=token, user=_user_out(user))
