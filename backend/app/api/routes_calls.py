"""WebRTC signaling relay for in-app audio/video calls. The server never
touches media (that flows browser-to-browser once WebRTC connects) - it
only relays SDP offers/answers and ICE candidates between the two
members' websocket connections. No phone number is ever exchanged,
which is what actually achieves "number masking" here, rather than
needing a telephony provider's masking product.

No TURN server is configured - calls work directly (or via STUN) between
peers that can reach each other, which covers same-network/localhost
demo use. A production deployment behind real NATs needs a TURN server
(e.g. coturn) added to the ICE server list on the frontend.
"""
import json
import logging
from datetime import datetime
from typing import Dict

from typing import List
from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from sqlalchemy import or_
from sqlalchemy.orm import Session
from jose import JWTError

from app.core.database import SessionLocal, get_db
from app.core.deps import get_current_user
from app.core.security import decode_access_token
from app.models.call_models import CallLog
from app.models.profile_models import Profile
from app.models.user_models import User
from app.schemas.call_schemas import CallLogOut
from app.services import interest_service, safety_service, profile_service, payment_service

logger = logging.getLogger("matrimony.calls")
router = APIRouter(tags=["calls"])
ws_router = APIRouter(prefix="/ws", tags=["calls"])

# profile_id (str) -> WebSocket. In-memory only - fine for a single-process
# demo deployment; a multi-worker deployment would need a shared pub/sub
# (Redis) so a call can be relayed across processes.
_connections: Dict[str, WebSocket] = {}
# frozenset({caller_id, callee_id}) -> CallLog.id of the in-progress call
_active_calls: Dict[frozenset, str] = {}


def _authenticate(db: Session, token: str) -> User | None:
    try:
        payload = decode_access_token(token)
    except JWTError:
        return None
    user = db.get(User, payload.get("sub"))
    if user is None or not user.is_active or user.profile is None:
        return None
    before = user.plan_tier
    payment_service.apply_plan_expiry(user)
    if user.plan_tier != before:
        db.commit()
        db.refresh(user)
    return user


@router.get("/api/calls/history", response_model=List[CallLogOut])
def call_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        return []
    rows = db.query(CallLog).filter(
        or_(CallLog.caller_profile_id == user.profile.id, CallLog.callee_profile_id == user.profile.id),
    ).order_by(CallLog.started_at.desc()).limit(50).all()
    out = []
    for r in rows:
        other_id = r.callee_profile_id if r.caller_profile_id == user.profile.id else r.caller_profile_id
        other = db.get(Profile, other_id)
        out.append(CallLogOut(
            id=r.id, call_type=r.call_type, status=r.status, started_at=r.started_at,
            ended_at=r.ended_at, duration_seconds=r.duration_seconds,
            outgoing=r.caller_profile_id == user.profile.id,
            other_profile=profile_service.to_card(other) if other else None,
        ))
    return out


@ws_router.websocket("/calls")
async def call_signaling(websocket: WebSocket, token: str = Query(...)):
    db = SessionLocal()
    user = _authenticate(db, token)
    if user is None:
        await websocket.close(code=4401)
        db.close()
        return

    profile_id = str(user.profile.id)
    await websocket.accept()
    _connections[profile_id] = websocket

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except ValueError:
                continue
            msg_type = msg.get("type")
            to_id = msg.get("to_profile_id")
            if not to_id:
                continue

            if msg_type == "call_offer":
                if not user.is_premium:
                    await websocket.send_text(json.dumps({"type": "error", "message": "Audio & video calling is a paid membership feature - upgrade to start calling."}))
                    continue
                if safety_service.is_blocked_either_way(db, user.profile.id, to_id):
                    await websocket.send_text(json.dumps({"type": "error", "message": "Cannot call this profile."}))
                    continue
                if not interest_service.are_connected(db, user.profile.id, to_id):
                    await websocket.send_text(json.dumps({"type": "error", "message": "You can only call an accepted connection."}))
                    continue
                call = CallLog(caller_profile_id=user.profile.id, callee_profile_id=to_id, call_type=msg.get("call_type", "video"))
                db.add(call)
                db.commit()
                db.refresh(call)
                _active_calls[frozenset([profile_id, to_id])] = str(call.id)

            elif msg_type == "call_answer":
                call_id = _active_calls.get(frozenset([profile_id, to_id]))
                if call_id:
                    call = db.get(CallLog, call_id)
                    if call:
                        call.status = "connected"
                        db.commit()

            elif msg_type in ("call_end", "call_reject"):
                call_id = _active_calls.pop(frozenset([profile_id, to_id]), None)
                if call_id:
                    call = db.get(CallLog, call_id)
                    if call:
                        call.ended_at = datetime.utcnow()
                        call.status = "ended" if msg_type == "call_end" else "missed"
                        if call.status == "ended":
                            call.duration_seconds = int((call.ended_at - call.started_at).total_seconds())
                        db.commit()

            target_ws = _connections.get(to_id)
            if target_ws:
                await target_ws.send_text(json.dumps({**msg, "from_profile_id": profile_id}))
            elif msg_type == "call_offer":
                await websocket.send_text(json.dumps({"type": "error", "message": "That member isn't online right now."}))

    except WebSocketDisconnect:
        pass
    finally:
        if _connections.get(profile_id) is websocket:
            del _connections[profile_id]
        db.close()
