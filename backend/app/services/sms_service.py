"""Pluggable SMS. SMS_PROVIDER=console (default) just logs - safe for
local/demo use, no account needed. Set SMS_PROVIDER=twilio plus the
TWILIO_* settings to actually send once real credentials exist. Mirrors
email_service.py's shape exactly - same reasoning applies."""
import logging
from typing import Protocol

from app.core.config import settings

logger = logging.getLogger("matrimony.sms")


class SMSProvider(Protocol):
    def send(self, to_phone: str, body: str) -> None: ...


class ConsoleSMSProvider:
    def send(self, to_phone: str, body: str) -> None:
        logger.info("[DEV SMS] to=%s\n%s", to_phone, body)


class TwilioSMSProvider:
    def send(self, to_phone: str, body: str) -> None:
        from twilio.rest import Client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(to=to_phone, from_=settings.TWILIO_FROM_NUMBER, body=body)


def get_provider() -> SMSProvider:
    if settings.SMS_PROVIDER == "twilio":
        return TwilioSMSProvider()
    return ConsoleSMSProvider()


def send_sms(to_phone: str, body: str) -> None:
    try:
        get_provider().send(to_phone, body)
    except Exception:
        logger.exception("Failed to send SMS to %s", to_phone)
