"""Nakshatra/Rashi-based Ashtakoot Guna Milan compatibility estimate.

This computes all 8 traditional Ashtakoot factors (Varna 1, Vashya 2,
Tara 3, Yoni 4, Graha Maitri 5, Gana 6, Bhakoot 7, Nadi 8 = 36 points),
using only nakshatra (star) and rashi (moon sign) names - not precise
birth-time/degree data, which this app doesn't collect. Vashya and
Bhakoot in particular have real half-sign boundary rules that need
degree-level precision to compute exactly; here they use the
commonly-published whole-sign simplification. This is a genuine,
documented estimate - not a substitute for a professional astrologer
working from a full birth chart, and callers must present it as such.
"""
from typing import Optional

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]
_NAK_INDEX = {n: i for i, n in enumerate(NAKSHATRAS)}

RASHIS = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena",
]
_RASHI_INDEX = {r: i for i, r in enumerate(RASHIS)}
RASHI_LORD = {
    "Mesha": "Mars", "Vrishabha": "Venus", "Mithuna": "Mercury", "Karka": "Moon", "Simha": "Sun", "Kanya": "Mercury",
    "Tula": "Venus", "Vrischika": "Mars", "Dhanu": "Jupiter", "Makara": "Saturn", "Kumbha": "Saturn", "Meena": "Jupiter",
}
VARNA = {
    "Karka": "brahmin", "Vrischika": "brahmin", "Meena": "brahmin",
    "Mesha": "kshatriya", "Simha": "kshatriya", "Dhanu": "kshatriya",
    "Vrishabha": "vaishya", "Kanya": "vaishya", "Makara": "vaishya",
    "Mithuna": "shudra", "Tula": "shudra", "Kumbha": "shudra",
}
_VARNA_RANK = {"brahmin": 4, "kshatriya": 3, "vaishya": 2, "shudra": 1}

# Simplified whole-sign Vashya grouping (real rule splits some signs at
# 15 degrees, which this app has no data to resolve).
VASHYA_GROUP = {
    "Mesha": "chatushpada", "Vrishabha": "chatushpada", "Simha": "chatushpada", "Dhanu": "chatushpada",
    "Mithuna": "manava", "Kanya": "manava", "Tula": "manava", "Kumbha": "manava",
    "Karka": "jalachara", "Meena": "jalachara", "Makara": "jalachara",
    "Vrischika": "keeta",
}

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
_GANA_POINTS = {
    ("deva", "deva"): 6, ("manushya", "manushya"): 6, ("rakshasa", "rakshasa"): 6,
    ("deva", "manushya"): 5, ("manushya", "deva"): 5,
    ("deva", "rakshasa"): 0, ("rakshasa", "deva"): 0,
    ("manushya", "rakshasa"): 0, ("rakshasa", "manushya"): 0,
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

YONI = {
    "Ashwini": "horse", "Shatabhisha": "horse",
    "Bharani": "elephant", "Revati": "elephant",
    "Krittika": "sheep", "Pushya": "sheep",
    "Rohini": "serpent", "Mrigashira": "serpent",
    "Ardra": "dog", "Mula": "dog",
    "Punarvasu": "cat", "Ashlesha": "cat",
    "Magha": "rat", "Purva Phalguni": "rat",
    "Uttara Phalguni": "cow", "Uttara Bhadrapada": "cow",
    "Hasta": "buffalo", "Swati": "buffalo",
    "Chitra": "tiger", "Vishakha": "tiger",
    "Anuradha": "deer", "Jyeshtha": "deer",
    "Purva Ashadha": "monkey", "Shravana": "monkey",
    "Uttara Ashadha": "mongoose",
    "Dhanishta": "lion", "Purva Bhadrapada": "lion",
}
_YONI_ENEMIES = {
    frozenset(["horse", "buffalo"]), frozenset(["elephant", "lion"]), frozenset(["sheep", "monkey"]),
    frozenset(["serpent", "mongoose"]), frozenset(["dog", "deer"]), frozenset(["cat", "rat"]),
    frozenset(["cow", "tiger"]),
}

# Standard Vedic planetary friendship (natural, not positional).
_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"}, "Moon": {"Sun", "Mercury"}, "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"}, "Jupiter": {"Sun", "Moon", "Mars"}, "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}
_ENEMIES = {
    "Sun": {"Venus", "Saturn"}, "Moon": set(), "Mars": {"Mercury"}, "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"}, "Venus": {"Sun", "Moon"}, "Saturn": {"Sun", "Moon", "Mars"},
}

MAX_SCORE = 36


class HoroscopeError(Exception):
    pass


def _norm(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    return value.strip().title()


def _tara_points(a: str, b: str) -> float:
    def tara_category(from_star, to_star):
        return ((_NAK_INDEX[to_star] - _NAK_INDEX[from_star]) % 9) + 1
    bad = {3, 5, 7}
    ab_ok = tara_category(a, b) not in bad
    ba_ok = tara_category(b, a) not in bad
    if ab_ok and ba_ok:
        return 3.0
    if ab_ok or ba_ok:
        return 1.5
    return 0.0


def _yoni_points(a: str, b: str) -> int:
    ya, yb = YONI[a], YONI[b]
    if ya == yb:
        return 4
    if frozenset([ya, yb]) in _YONI_ENEMIES:
        return 0
    return 2


def _graha_maitri_points(rashi_a: Optional[str], rashi_b: Optional[str]) -> Optional[float]:
    if rashi_a not in RASHI_LORD or rashi_b not in RASHI_LORD:
        return None
    la, lb = RASHI_LORD[rashi_a], RASHI_LORD[rashi_b]
    if la == lb:
        return 5.0
    a_to_b = "friend" if lb in _FRIENDS.get(la, set()) else ("enemy" if lb in _ENEMIES.get(la, set()) else "neutral")
    b_to_a = "friend" if la in _FRIENDS.get(lb, set()) else ("enemy" if la in _ENEMIES.get(lb, set()) else "neutral")
    scale = {
        ("friend", "friend"): 5.0, ("friend", "neutral"): 4.0, ("neutral", "friend"): 4.0,
        ("neutral", "neutral"): 3.0, ("friend", "enemy"): 1.0, ("enemy", "friend"): 1.0,
        ("neutral", "enemy"): 0.5, ("enemy", "neutral"): 0.5, ("enemy", "enemy"): 0.0,
    }
    return scale[(a_to_b, b_to_a)]


def _varna_points(rashi_a: Optional[str], rashi_b: Optional[str]) -> Optional[int]:
    if rashi_a not in VARNA or rashi_b not in VARNA:
        return None
    return 1 if _VARNA_RANK[VARNA[rashi_b]] >= _VARNA_RANK[VARNA[rashi_a]] else 0


def _vashya_points(rashi_a: Optional[str], rashi_b: Optional[str]) -> Optional[int]:
    if rashi_a not in VASHYA_GROUP or rashi_b not in VASHYA_GROUP:
        return None
    ga, gb = VASHYA_GROUP[rashi_a], VASHYA_GROUP[rashi_b]
    if ga == gb:
        return 2
    if "keeta" in (ga, gb):
        return 0
    return 1


def _bhakoot_points(rashi_a: Optional[str], rashi_b: Optional[str]) -> Optional[int]:
    if rashi_a not in _RASHI_INDEX or rashi_b not in _RASHI_INDEX:
        return None
    ia, ib = _RASHI_INDEX[rashi_a], _RASHI_INDEX[rashi_b]
    count_ab = ((ib - ia) % 12) + 1
    count_ba = ((ia - ib) % 12) + 1
    dosha_pairs = {(2, 12), (12, 2), (6, 8), (8, 6), (5, 9), (9, 5)}
    return 0 if (count_ab, count_ba) in dosha_pairs else 7


def compute_compatibility(
    star_a: Optional[str], star_b: Optional[str], dosham_a: Optional[str], dosham_b: Optional[str],
    rashi_a: Optional[str] = None, rashi_b: Optional[str] = None,
) -> dict:
    a, b = _norm(star_a), _norm(star_b)
    if a not in GANA or b not in GANA:
        raise HoroscopeError("Both profiles need a recognized Star/Nakshatra on file to estimate compatibility.")
    ra, rb = _norm(rashi_a), _norm(rashi_b)

    gana_points = _GANA_POINTS.get((GANA[a], GANA[b]), 0)
    nadi_dosha = NADI[a] == NADI[b]
    nadi_points = 0 if nadi_dosha else 8
    tara_points = _tara_points(a, b)
    yoni_points = _yoni_points(a, b)

    varna_points = _varna_points(ra, rb)
    vashya_points = _vashya_points(ra, rb)
    graha_maitri_points = _graha_maitri_points(ra, rb)
    bhakoot_points = _bhakoot_points(ra, rb)

    rashi_factors = [varna_points, vashya_points, graha_maitri_points, bhakoot_points]
    rashi_available = all(f is not None for f in rashi_factors)
    rashi_total = sum(f for f in rashi_factors if f is not None)

    nakshatra_total = gana_points + nadi_points + tara_points + yoni_points
    total = nakshatra_total + rashi_total
    # gana(6) + nadi(8) + tara(3) + yoni(4) = 21 always available from nakshatra alone;
    # varna(1) + vashya(2) + graha_maitri(5) + bhakoot(7) = 15 more once rashi is known.
    max_applicable = 21 + (15 if rashi_available else 0)

    manglik_a = (dosham_a or "").lower() == "manglik"
    manglik_b = (dosham_b or "").lower() == "manglik"

    notes = ["36-point Ashtakoot estimate from star/rashi names only - not a substitute for a full birth-chart reading."]
    if not rashi_available:
        notes.append("Varna, Vashya, Graha Maitri, and Bhakoot need Raasi/Moon sign on both profiles - add it for the full score.")

    return {
        "score": round(total, 1),
        "max_score": max_applicable,
        "percentage": round(total / max_applicable * 100) if max_applicable else 0,
        "factors": {
            "varna": varna_points, "vashya": vashya_points, "tara": tara_points, "yoni": yoni_points,
            "graha_maitri": graha_maitri_points, "gana": gana_points, "bhakoot": bhakoot_points, "nadi": nadi_points,
        },
        "gana_a": GANA[a], "gana_b": GANA[b], "gana_points": gana_points,
        "nadi_a": NADI[a], "nadi_b": NADI[b], "nadi_dosha": nadi_dosha, "nadi_points": nadi_points,
        "manglik_mismatch": manglik_a != manglik_b,
        "note": " ".join(notes),
    }
