"""Pluggable outbound email. EMAIL_PROVIDER=console (default) just logs -
safe for local/demo use, no account needed. Set EMAIL_PROVIDER=smtp plus
the SMTP_* settings to actually send once real credentials exist."""
import logging
import smtplib
from email.mime.text import MIMEText
from typing import Protocol

from app.core.config import settings

logger = logging.getLogger("matrimony.email")


class EmailProvider(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class ConsoleEmailProvider:
    """Dev/demo stub - logs instead of sending. Lets every email-driven
    flow (OTP, password reset, notifications) be exercised end-to-end
    without an SMTP account."""

    def send(self, to: str, subject: str, body: str) -> None:
        logger.info("[DEV EMAIL] to=%s subject=%r\n%s", to, subject, body)


class SMTPEmailProvider:
    def send(self, to: str, subject: str, body: str) -> None:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_FROM
        msg["To"] = to
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USER:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAIL_FROM, [to], msg.as_string())
        logger.info("Sent email to %s via SMTP (%s)", to, settings.SMTP_HOST)


def get_provider() -> EmailProvider:
    if settings.EMAIL_PROVIDER == "smtp":
        return SMTPEmailProvider()
    return ConsoleEmailProvider()


def send_email(to: str, subject: str, body: str) -> None:
    try:
        get_provider().send(to, subject, body)
    except Exception:
        # Email is a convenience layer (OTP/notifications), never the
        # reason a request the user is waiting on should fail.
        logger.exception("Failed to send email to %s", to)
