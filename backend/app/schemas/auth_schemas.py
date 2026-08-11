from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, field_validator


class RegisterIn(BaseModel):
    email: EmailStr
    phone: Optional[str] = None
    password: str
    accepted_terms: bool
    captcha_token: str
    captcha_answer: str
    referral_code: Optional[str] = None

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v

    @field_validator("accepted_terms")
    @classmethod
    def must_accept_terms(cls, v: bool) -> bool:
        if not v:
            raise ValueError("You must accept the Terms of Service and Privacy Policy.")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: UUID
    email: str
    phone: Optional[str] = None
    is_admin: bool
    has_profile: bool = False
    email_verified: bool = False
    phone_verified: bool = False
    is_premium: bool = False
    plan_tier: str = "free"
    plan_expires_at: Optional[datetime] = None
    phone_reveal_credits: int = 0
    email_reveal_credits: int = 0
    message_credits: int = 0
    referral_code: str = ""


class OTPVerifyIn(BaseModel):
    code: str


class UpdatePhoneIn(BaseModel):
    phone: str


class DeleteAccountIn(BaseModel):
    password: str


class UserAdminOut(BaseModel):
    id: UUID
    email: str
    phone: Optional[str] = None
    is_admin: bool
    is_active: bool
    email_verified: bool
    phone_verified: bool
    is_premium: bool = False
    plan_tier: str
    plan_expires_at: Optional[datetime] = None
    total_paid_inr: int = 0
    last_payment_at: Optional[datetime] = None
    created_at: datetime
    profile_id: Optional[UUID] = None
    profile_full_name: Optional[str] = None
    profile_status: Optional[str] = None


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class ResetPasswordIn(BaseModel):
    email: EmailStr
    code: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return v


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
