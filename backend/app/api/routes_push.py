from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.push_models import PushSubscription
from app.models.user_models import User
from app.schemas.push_schemas import PushSubscribeIn, VapidKeyOut

router = APIRouter(prefix="/api/push", tags=["push"])


@router.get("/vapid-public-key", response_model=VapidKeyOut)
def vapid_public_key():
    return VapidKeyOut(public_key=settings.VAPID_PUBLIC_KEY)


@router.post("/subscribe", status_code=204)
def subscribe(payload: PushSubscribeIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(PushSubscription).filter(PushSubscription.endpoint == payload.endpoint).first()
    if existing:
        existing.user_id = user.id
        existing.p256dh_key = payload.p256dh_key
        existing.auth_key = payload.auth_key
    else:
        db.add(PushSubscription(user_id=user.id, endpoint=payload.endpoint, p256dh_key=payload.p256dh_key, auth_key=payload.auth_key))
    db.commit()


@router.delete("/subscribe", status_code=204)
def unsubscribe(endpoint: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(PushSubscription).filter(PushSubscription.endpoint == endpoint, PushSubscription.user_id == user.id).delete()
    db.commit()
