import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, Enum, ForeignKey, Date
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.core.database import Base


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class ProfileStatus(str, enum.Enum):
    PENDING = "pending"     # awaiting admin approval, not yet visible in search
    APPROVED = "approved"
    REJECTED = "rejected"


class Profile(Base):
    """One row per user, holding every matrimony-specific field. Grouped
    into the same sections a real matrimony profile form uses (personal,
    family, education & career, horoscope, partner preferences) purely
    via column-name prefixes - one flat table is simpler to keep in sync
    with the Elasticsearch document than five joined tables would be, and
    nothing here is queried independently of the whole profile."""
    __tablename__ = "profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    # --- Personal ---
    full_name = Column(String(150), nullable=False)
    gender = Column(Enum(Gender, values_callable=lambda o: [e.value for e in o]), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    height_cm = Column(Integer, nullable=True)
    weight_kg = Column(Integer, nullable=True)
    marital_status = Column(String(30), nullable=True)  # never_married | divorced | widowed | awaiting_divorce
    mother_tongue = Column(String(50), nullable=True)
    religion = Column(String(50), nullable=True)
    caste = Column(String(80), nullable=True)
    sub_caste = Column(String(80), nullable=True)
    physical_status = Column(String(30), nullable=True)  # normal | physically_challenged
    about_me = Column(Text, nullable=True)
    profile_created_by = Column(String(30), nullable=True)  # self | parent | sibling | relative | friend

    # --- Location ---
    country = Column(String(60), nullable=True)
    state = Column(String(60), nullable=True)
    city = Column(String(60), nullable=True)

    # --- Family ---
    father_name = Column(String(100), nullable=True)
    father_occupation = Column(String(100), nullable=True)
    mother_name = Column(String(100), nullable=True)
    mother_occupation = Column(String(100), nullable=True)
    siblings_count = Column(Integer, nullable=True)
    family_type = Column(String(20), nullable=True)  # nuclear | joint
    family_status = Column(String(30), nullable=True)  # middle_class | upper_middle_class | rich | affluent
    native_place = Column(String(100), nullable=True)

    # --- Education & career ---
    highest_education = Column(String(100), nullable=True)
    education_detail = Column(String(200), nullable=True)
    occupation = Column(String(100), nullable=True)
    occupation_detail = Column(String(200), nullable=True)
    employed_in = Column(String(30), nullable=True)  # government | private | business | not_employed
    annual_income = Column(Integer, nullable=True)  # in INR, whole rupees

    # --- Horoscope (basic fields - no calculation engine in this MVP) ---
    birth_time = Column(String(20), nullable=True)  # "HH:MM" - free text, birth records aren't always precise
    birth_place = Column(String(100), nullable=True)
    star_nakshatra = Column(String(50), nullable=True)
    raasi_moon_sign = Column(String(50), nullable=True)
    gothram = Column(String(50), nullable=True)
    dosham = Column(String(20), nullable=True)  # none | manglik | other | not_sure

    # --- Partner preferences ---
    pref_age_min = Column(Integer, nullable=True)
    pref_age_max = Column(Integer, nullable=True)
    pref_height_min_cm = Column(Integer, nullable=True)
    pref_height_max_cm = Column(Integer, nullable=True)
    pref_marital_status = Column(JSONB, nullable=True)  # list[str]
    pref_religion = Column(JSONB, nullable=True)        # list[str]
    pref_caste = Column(JSONB, nullable=True)            # list[str]
    pref_education = Column(String(200), nullable=True)
    pref_occupation = Column(String(200), nullable=True)
    pref_income_min = Column(Integer, nullable=True)
    pref_location = Column(String(200), nullable=True)

    # --- Photos ---
    photos = Column(JSONB, nullable=False, default=list)  # list[{"url", "is_primary"}]
    photo_privacy = Column(String(20), nullable=False, default="all_members")  # all_members | connections_only

    # --- Privacy & visibility ---
    contact_visible = Column(String(20), nullable=False, default="connections_only")  # all_members | connections_only | premium_only
    is_hidden = Column(Boolean, nullable=False, default=False)  # "pause my profile" - excluded from search entirely
    boost_until = Column(DateTime, nullable=True)  # paid spotlight - profile ranks above non-boosted in search while set

    status = Column(Enum(ProfileStatus, values_callable=lambda o: [e.value for e in o]), nullable=False, default=ProfileStatus.PENDING)
    rejection_reason = Column(String(300), nullable=True)

    # --- Identity verification (separate from moderation status above -
    # a profile can be approved and visible while still not carrying the
    # "Verified" badge, which requires the member to submit an ID/photo
    # for an admin to manually confirm) ---
    verification_status = Column(String(20), nullable=False, default="none")  # none | pending | verified | rejected
    is_verified = Column(Boolean, nullable=False, default=False)
    # Member-submitted ID/selfie evidence for the verification request above -
    # only ever exposed to the profile owner and admins (see routes_profiles).
    verification_document_url = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="profile")
