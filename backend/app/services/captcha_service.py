"""Self-hosted CAPTCHA: a simple arithmetic challenge, no external
account/API key needed. The answer is embedded in a short-lived signed
JWT returned to the client alongside the question - verifying it back
doesn't need any server-side storage (unlike OTP codes, a captcha
challenge has no user to associate it with yet at registration time).

Swap-in path for a real provider (hCaptcha/Turnstile/reCAPTCHA) once
you have a site key: replace generate_challenge/verify with calls to
the provider's API and drop the client-side math question UI - see
DEPLOYMENT.md.
"""
import random
from datetime import datetime, timedelta

from jose import JWTError, jwt

from app.core.config import settings

_EXPIRE_MINUTES = 10


def generate_challenge() -> dict:
    a, b = random.randint(1, 9), random.randint(1, 9)
    question = f"What is {a} + {b}?"
    expire = datetime.utcnow() + timedelta(minutes=_EXPIRE_MINUTES)
    token = jwt.encode({"answer": str(a + b), "exp": expire}, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return {"question": question, "token": token}


def verify(token: str, answer: str) -> bool:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return False
    return payload.get("answer") == (answer or "").strip()
