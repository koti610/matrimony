"""Composite match-percentage score - a weighted overlap between one
profile's stated partner preferences and a candidate's actual details.
Distinct from horoscope_service's astrological score; this is plain
preference-matching, the same "85% match" signal real matrimony sites
show on every card.

candidate accepts either a Profile ORM object or an Elasticsearch hit
dict (search results only carry a flat subset of fields, no
date_of_birth) - _field() reads either shape uniformly."""
from typing import Optional

from app.services.profile_service import compute_age

WEIGHTS = {"age": 20, "height": 10, "marital_status": 10, "religion": 20, "caste": 15, "education": 10, "location": 15}


def _field(candidate, name, default=None):
    if isinstance(candidate, dict):
        return candidate.get(name, default)
    return getattr(candidate, name, default)


def _candidate_age(candidate) -> Optional[int]:
    if isinstance(candidate, dict):
        return candidate.get("age")
    return compute_age(candidate.date_of_birth)


def _in_range(value: Optional[int], lo: Optional[int], hi: Optional[int]) -> Optional[bool]:
    if value is None or (lo is None and hi is None):
        return None
    if lo is not None and value < lo:
        return False
    if hi is not None and value > hi:
        return False
    return True


def composite_score(viewer_profile, candidate) -> int:
    """Score is from viewer_profile's stated preferences against the
    candidate's actual fields - directional, like a real "match %" (A's
    85% match with B isn't necessarily B's 85% match with A)."""
    earned = 0.0
    possible = 0.0

    age_ok = _in_range(_candidate_age(candidate), viewer_profile.pref_age_min, viewer_profile.pref_age_max)
    if age_ok is not None:
        possible += WEIGHTS["age"]
        earned += WEIGHTS["age"] if age_ok else 0

    height_ok = _in_range(_field(candidate, "height_cm"), viewer_profile.pref_height_min_cm, viewer_profile.pref_height_max_cm)
    if height_ok is not None:
        possible += WEIGHTS["height"]
        earned += WEIGHTS["height"] if height_ok else 0

    if viewer_profile.pref_marital_status:
        possible += WEIGHTS["marital_status"]
        if _field(candidate, "marital_status") in viewer_profile.pref_marital_status:
            earned += WEIGHTS["marital_status"]

    if viewer_profile.pref_religion:
        possible += WEIGHTS["religion"]
        if _field(candidate, "religion") in viewer_profile.pref_religion:
            earned += WEIGHTS["religion"]

    if viewer_profile.pref_caste:
        possible += WEIGHTS["caste"]
        if _field(candidate, "caste") in viewer_profile.pref_caste:
            earned += WEIGHTS["caste"]

    if viewer_profile.pref_education:
        possible += WEIGHTS["education"]
        candidate_education = _field(candidate, "highest_education")
        if candidate_education and viewer_profile.pref_education.lower() in candidate_education.lower():
            earned += WEIGHTS["education"]

    if viewer_profile.pref_location:
        possible += WEIGHTS["location"]
        pref_loc = viewer_profile.pref_location.lower()
        candidate_city, candidate_state = _field(candidate, "city"), _field(candidate, "state")
        if (candidate_city and candidate_city.lower() in pref_loc) or (candidate_state and candidate_state.lower() in pref_loc):
            earned += WEIGHTS["location"]

    if possible == 0:
        return 50  # no preferences stated yet - neutral score rather than 0 or 100
    return round(earned / possible * 100)
