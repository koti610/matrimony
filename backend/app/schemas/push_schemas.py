from pydantic import BaseModel


class PushSubscribeIn(BaseModel):
    endpoint: str
    p256dh_key: str
    auth_key: str


class VapidKeyOut(BaseModel):
    public_key: str
