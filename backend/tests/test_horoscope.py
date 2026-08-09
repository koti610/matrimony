import pytest

from app.services import horoscope_service
from tests.conftest import register_and_login, create_profile, approve_profile


def test_same_nadi_is_a_dosha():
    result = horoscope_service.compute_compatibility("Ashwini", "Ardra", None, None)
    assert result["nadi_dosha"] is True
    assert result["nadi_points"] == 0


def test_different_nadi_full_points():
    result = horoscope_service.compute_compatibility("Ashwini", "Bharani", None, None)
    assert result["nadi_dosha"] is False
    assert result["nadi_points"] == 8


def test_same_gana_full_gana_points():
    result = horoscope_service.compute_compatibility("Ashwini", "Hasta", None, None)  # both deva
    assert result["gana_points"] == 6


def test_manglik_mismatch_flagged():
    result = horoscope_service.compute_compatibility("Ashwini", "Bharani", "manglik", "none")
    assert result["manglik_mismatch"] is True


def test_unknown_star_raises():
    with pytest.raises(horoscope_service.HoroscopeError):
        horoscope_service.compute_compatibility("Not A Real Star", "Ashwini", None, None)


def test_compatibility_endpoint(client, unique_email):
    a_token = register_and_login(client, f"a-{unique_email}")
    a_profile = create_profile(client, a_token, "Compat A", "male", star_nakshatra="Ashwini")
    approve_profile(client, a_profile["id"])

    b_token = register_and_login(client, f"b-{unique_email}")
    b_profile = create_profile(client, b_token, "Compat B", "female", star_nakshatra="Bharani")
    approve_profile(client, b_profile["id"])

    resp = client.get(f"/api/profiles/{b_profile['id']}/compatibility", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["max_score"] == 21  # no raasi on either profile - only the 4 nakshatra-derived factors apply
    assert 0 <= body["score"] <= 21


def test_full_36_point_score_with_rashi():
    result = horoscope_service.compute_compatibility("Ashwini", "Bharani", None, None, "Mesha", "Vrishabha")
    assert result["max_score"] == 36
    assert result["factors"]["varna"] is not None
    assert result["factors"]["bhakoot"] is not None


def test_bhakoot_dosha_pair():
    # Mesha(1) and Vrischika(8): count 8 and 6 -> the 6-8 dosha pair
    result = horoscope_service.compute_compatibility("Ashwini", "Bharani", None, None, "Mesha", "Vrischika")
    assert result["factors"]["bhakoot"] == 0
