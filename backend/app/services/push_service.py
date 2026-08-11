"""Web Push via VAPID - a W3C standard, sent directly to whichever push
service the user's browser uses (Chrome/FCM, Firefox/Mozilla, etc.) with
no SaaS account of our own required, unlike Firebase Cloud Messaging's
usual setup. See app/core/config.py for the keypair."""
import base64
import json
import logging

from pywebpush import WebPushException, webpush
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.push_models import PushSubscription

logger = logging.getLogger("matrimony.push")


def _private_key_pem() -> str:
    return base64.b64decode(settings.VAPID_PRIVATE_KEY_PEM_B64).decode()


def notify_user(db: Session, user_id, title: str, body: str, url: str = "/") -> None:
    """Best-effort: push is a convenience layer, never the reason a
    request the user is waiting on should fail (same reasoning as
    email_service/sms_service)."""
    subs = db.query(PushSubscription).filter(PushSubscription.user_id == user_id).all()
    payload = json.dumps({"title": title, "body": body, "url": url})

    for sub in subs:
        try:
            webpush(
                subscription_info={
                    "endpoint": sub.endpoint,
                    "keys": {"p256dh": sub.p256dh_key, "auth": sub.auth_key},
                },
                data=payload,
                vapid_private_key=_private_key_pem(),
                vapid_claims={"sub": f"mailto:{settings.VAPID_CONTACT_EMAIL}"},
            )
        except WebPushException as exc:
            status = getattr(exc.response, "status_code", None)
            if status in (404, 410):
                # Subscription is gone (browser data cleared, uninstalled,
                # etc.) - remove it so we stop retrying forever.
                db.delete(sub)
            else:
                logger.warning("Push send failed (status=%s): %s", status, exc)
        except Exception:
            logger.exception("Unexpected error sending push notification")

    db.commit()
