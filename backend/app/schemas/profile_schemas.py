from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.models.profile_models import Gender, ProfileStatus


class PhotoOut(BaseModel):
    url: str
    is_primary: bool = False


class ProfileBase(BaseModel):
    full_name: str
    gender: Gender
    date_of_birth: date
    height_cm: Optional[int] = None
    weight_kg: Optional[int] = None
    marital_status: Optional[str] = None
    mother_tongue: Optional[str] = None
    religion: Optional[str] = None
    caste: Optional[str] = None
    sub_caste: Optional[str] = None
    physical_status: Optional[str] = None
    about_me: Optional[str] = None
    profile_created_by: Optional[str] = None

    country: Optional[str] = None
    state: Optional[str] = None
    city: Optional[str] = None

    father_name: Optional[str] = None
    father_occupation: Optional[str] = None
    mother_name: Optional[str] = None
    mother_occupation: Optional[str] = None
    siblings_count: Optional[int] = None
    family_type: Optional[str] = None
    family_status: Optional[str] = None
    native_place: Optional[str] = None

    highest_education: Optional[str] = None
    education_detail: Optional[str] = None
    occupation: Optional[str] = None
    occupation_detail: Optional[str] = None
    employed_in: Optional[str] = None
    annual_income: Optional[int] = None

    birth_time: Optional[str] = None
    birth_place: Optional[str] = None
    star_nakshatra: Optional[str] = None
    raasi_moon_sign: Optional[str] = None
    gothram: Optional[str] = None
    dosham: Optional[str] = None

    pref_age_min: Optional[int] = None
    pref_age_max: Optional[int] = None
    pref_height_min_cm: Optional[int] = None
    pref_height_max_cm: Optional[int] = None
    pref_marital_status: Optional[List[str]] = None
    pref_religion: Optional[List[str]] = None
    pref_caste: Optional[List[str]] = None
    pref_education: Optional[str] = None
    pref_occupation: Optional[str] = None
    pref_income_min: Optional[int] = None
    pref_location: Optional[str] = None

    photo_privacy: Optional[str] = "all_members"

    @field_validator("date_of_birth")
    @classmethod
    def must_be_adult(cls, v: date) -> date:
        age = (date.today() - v).days / 365.25
        if age < 18:
            raise ValueError("Profile owner must be at least 18 years old.")
        if age > 100:
            raise ValueError("Please check the date of birth.")
        return v


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(ProfileBase):
    pass


class ProfileOut(ProfileBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    photos: List[PhotoOut] = []
    status: ProfileStatus
    rejection_reason: Optional[str] = None
    verification_status: str = "none"
    is_verified: bool = False
    is_premium: bool = False
    created_at: datetime
    age: Optional[int] = None  # computed - see profile_service.to_out


class ProfileCardOut(BaseModel):
    """Slim shape for search results / lists - avoids shipping every
    field (partner preferences, family details) for a grid of 20 cards."""
    id: UUID
    full_name: str
    age: Optional[int] = None
    height_cm: Optional[int] = None
    religion: Optional[str] = None
    caste: Optional[str] = None
    mother_tongue: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    highest_education: Optional[str] = None
    occupation: Optional[str] = None
    marital_status: Optional[str] = None
    primary_photo: Optional[str] = None
    photo_privacy: Optional[str] = "all_members"
    is_verified: bool = False


class SearchFiltersIn(BaseModel):
    q: Optional[str] = None
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    height_min_cm: Optional[int] = None
    height_max_cm: Optional[int] = None
    marital_status: Optional[List[str]] = None
    religion: Optional[List[str]] = None
    caste: Optional[List[str]] = None
    mother_tongue: Optional[List[str]] = None
    city: Optional[str] = None
    state: Optional[str] = None
    highest_education: Optional[str] = None
    occupation: Optional[str] = None
    income_min: Optional[int] = None
    page: int = 1
    page_size: int = 20


class SearchResultOut(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[ProfileCardOut]


class AdminModerateIn(BaseModel):
    status: ProfileStatus
    rejection_reason: Optional[str] = None
