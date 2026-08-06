"""Simplified Nakshatra-based compatibility estimate.

This is NOT the full 36-point Ashtakoot Guna Milan system - a real
calculation needs precise birth-chart placements (rashi lords, planetary
positions) that this app doesn't collect. What's implemented here covers
two of the eight traditional factors that can be derived from nakshatra
name alone: Gana (temperament, 6 points) and Nadi (health/genetic
compatibility, 8 points) - 14 points total. Callers must present this as
an informal estimate, not a substitute for a professional astrologer.
"""
from typing import Optional

GANA = {
    "Ashwini": "deva", "Mrigashira": "deva", "Punarvasu": "deva", "Pushya": "deva",
    "Hasta": "deva", "Swati": "deva", "Anuradha": "deva", "Shravana": "deva", "Revati": "deva",
    "Bharani": "manushya", "Rohini": "manushya", "Ardra": "manushya", "Purva Phalguni": "manushya",
    "Uttara Phalguni": "manushya", "Purva Ashadha": "manushya", "Uttara Ashadha": "manushya",
    "Purva Bhadrapada": "manushya", "Uttara Bhadrapada": "manushya",
    "Krittika": "rakshasa", "Ashlesha": "rakshasa", "Magha": "rakshasa", "Chitra": "rakshasa",
    "Vishakha": "rakshasa", "Jyeshtha": "rakshasa", "Mula": "rakshasa", "Dhanishta": "rakshasa",
    "Shatabhisha": "rakshasa",
}

NADI = {
    "Ashwini": "aadi", "Ardra": "aadi", "Punarvasu": "aadi", "Uttara Phalguni": "aadi", "Hasta": "aadi",
    "Jyeshtha": "aadi", "Mula": "aadi", "Shatabhisha": "aadi", "Purva Bhadrapada": "aadi",
    "Bharani": "madhya", "Mrigashira": "madhya", "Pushya": "madhya", "Purva Phalguni": "madhya",
    "Chitra": "madhya", "Anuradha": "madhya", "Purva Ashadha": "madhya", "Dhanishta": "madhya",
    "Uttara Bhadrapada": "madhya",
    "Krittika": "antya", "Rohini": "antya", "Ashlesha": "antya", "Magha": "antya", "Swati": "antya",
    "Vishakha": "antya", "Uttara Ashadha": "antya", "Shravana": "antya", "Revati": "antya",
}

_GANA_POINTS = {
    ("deva", "deva"): 6, ("manushya", "manushya"): 6, ("rakshasa", "rakshasa"): 6,
    ("deva", "manushya"): 5, ("manushya", "deva"): 5,
    ("deva", "rakshasa"): 0, ("rakshasa", "deva"): 0,
    ("manushya", "rakshasa"): 0, ("rakshasa", "manushya"): 0,
}

MAX_SCORE = 14


class HoroscopeError(Exception):
    pass


def _normalize(star: Optional[str]) -> Optional[str]:
    if not star:
        return None
    return star.strip().title()


def compute_compatibility(star_a: Optional[str], star_b: Optional[str], dosham_a: Optional[str], dosham_b: Optional[str]) -> dict:
    a, b = _normalize(star_a), _normalize(star_b)
    if a not in GANA or b not in GANA:
        raise HoroscopeError("Both profiles need a recognized Star/Nakshatra on file to estimate compatibility.")

    gana_a, gana_b = GANA[a], GANA[b]
    gana_points = _GANA_POINTS.get((gana_a, gana_b), 0)

    nadi_a, nadi_b = NADI[a], NADI[b]
    nadi_dosha = nadi_a == nadi_b
    nadi_points = 0 if nadi_dosha else 8

    total = gana_points + nadi_points
    manglik_a = (dosham_a or "").lower() == "manglik"
    manglik_b = (dosham_b or "").lower() == "manglik"

    return {
        "score": total,
        "max_score": MAX_SCORE,
        "percentage": round(total / MAX_SCORE * 100),
        "gana_a": gana_a, "gana_b": gana_b, "gana_points": gana_points,
        "nadi_a": nadi_a, "nadi_b": nadi_b, "nadi_dosha": nadi_dosha, "nadi_points": nadi_points,
        "manglik_mismatch": manglik_a != manglik_b,
        "note": (
            "Simplified estimate based on Gana + Nadi only (14 of the traditional 36 Ashtakoot points). "
            "Consult a family astrologer for a complete horoscope match."
        ),
    }
