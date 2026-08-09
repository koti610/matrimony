from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

from app.core.choices import (
    CONTACT_VISIBILITY, DOSHAM_OPTIONS, EMPLOYED_IN, FAMILY_STATUSES, FAMILY_TYPES, INDIAN_STATES,
    MARITAL_STATUSES, MOTHER_TONGUES, PHYSICAL_STATUSES, PROFILE_CREATED_BY, RELIGIONS,
)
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
    contact_visible: Optional[str] = "connections_only"
    is_hidden: Optional[bool] = False

    @field_validator("date_of_birth")
    @classmethod
    def must_be_adult(cls, v: date) -> date:
        age = (date.today() - v).days / 365.25
        if age < 18:
            raise ValueError("Profile owner must be at least 18 years old.")
        if age > 100:
            raise ValueError("Please check the date of birth.")
        return v


def _choice_validator(field_name: str, choices: list):
    @field_validator(field_name)
    @classmethod
    def _validate(cls, v):
        if v and v not in choices:
            raise ValueError(f"'{v}' is not a recognized value for {field_name}.")
        return v
    return _validate


class ProfileCreate(ProfileBase):
    """The write path (create + update, see ProfileUpdate below) - unlike
    ProfileOut, this enforces the fixed vocabularies in app/core/choices.py
    so new saves can't drift into inconsistent casing/spelling. ProfileOut
    stays permissive so profiles saved before a field had a fixed
    vocabulary still read back fine."""
    _v_religion = _choice_validator("religion", RELIGIONS)
    _v_marital_status = _choice_validator("marital_status", MARITAL_STATUSES)
    _v_physical_status = _choice_validator("physical_status", PHYSICAL_STATUSES)
    _v_family_type = _choice_validator("family_type", FAMILY_TYPES)
    _v_family_status = _choice_validator("family_status", FAMILY_STATUSES)
    _v_employed_in = _choice_validator("employed_in", EMPLOYED_IN)
    _v_dosham = _choice_validator("dosham", DOSHAM_OPTIONS)
    _v_profile_created_by = _choice_validator("profile_created_by", PROFILE_CREATED_BY)
    _v_mother_tongue = _choice_validator("mother_tongue", MOTHER_TONGUES)
    _v_state = _choice_validator("state", INDIAN_STATES)
    _v_contact_visible = _choice_validator("contact_visible", CONTACT_VISIBILITY)


class ProfileUpdate(ProfileCreate):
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
    verification_document_url: Optional[str] = None
    created_at: datetime
    age: Optional[int] = None  # computed - see profile_service.to_out
    is_boosted: bool = False  # computed - see profile_service.to_out
    revealed_phone: Optional[str] = None  # computed per-viewer - see routes_profiles.view_profile
    revealed_email: Optional[str] = None  # computed per-viewer - see routes_profiles.view_profile
    compatibility_percentage: Optional[int] = None  # computed - see match_service.composite_score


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
    is_boosted: bool = False
    compatibility_percentage: Optional[int] = None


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
