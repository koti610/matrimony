from typing import Optional


def normalize_free_text(value: Optional[str]) -> Optional[str]:
    """Trims and title-cases free-text fields that have no fixed
    vocabulary (city, caste) so "Hyderabad" / "hyderabad " / "HYDERABAD"
    all end up stored - and therefore searchable - identically. Used both
    when saving a profile (profile_service) and when building search
    filters (search_service) so both sides compare the same canonical form."""
    if not value:
        return value
    return " ".join(value.strip().split()).title()
