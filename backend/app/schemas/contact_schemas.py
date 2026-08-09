from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, EmailStr


class ContactMessageIn(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


class ContactMessageOut(BaseModel):
    id: UUID
    name: str
    email: str
    subject: str
    message: str
    is_resolved: bool
    created_at: datetime
