import time

from tests.conftest import register_and_login, create_profile, approve_profile


def _search(client, token, **filters):
    resp = client.post("/api/search/profiles", json={"page": 1, "page_size": 20, **filters},
                        headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_unapproved_profile_not_in_search(client, unique_email):
    male_token = register_and_login(client, unique_email)
    create_profile(client, male_token, "Search Test Male", "male")

    female_email = f"female-{unique_email}"
    female_token = register_and_login(client, female_email)
    profile = create_profile(client, female_token, "Search Test Female Unapproved", "female")
    assert profile["status"] == "pending"

    time.sleep(1)  # ES index refresh
    result = _search(client, male_token)
    names = [r["full_name"] for r in result["results"]]
    assert "Search Test Female Unapproved" not in names


def test_approved_opposite_gender_profile_appears_in_search(client, unique_email):
    male_email = f"male-{unique_email}"
    male_token = register_and_login(client, male_email)
    create_profile(client, male_token, "Search Test Male 2", "male")

    female_email = f"female-{unique_email}"
    female_token = register_and_login(client, female_email)
    profile = create_profile(client, female_token, "Search Test Female Approved", "female", city="Vijayawada")
    approve_profile(client, profile["id"])

    time.sleep(1)
    result = _search(client, male_token, city="Vijayawada")
    names = [r["full_name"] for r in result["results"]]
    assert "Search Test Female Approved" in names


def test_search_requires_profile(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.post("/api/search/profiles", json={"page": 1, "page_size": 20}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 422


def test_view_profile_not_found_for_stranger_pending_profile(client, unique_email):
    owner_email = f"owner-{unique_email}"
    owner_token = register_and_login(client, owner_email)
    profile = create_profile(client, owner_token, "Pending Owner", "male")

    viewer_email = f"viewer-{unique_email}"
    viewer_token = register_and_login(client, viewer_email)
    create_profile(client, viewer_token, "Viewer Female", "female")

    resp = client.get(f"/api/profiles/{profile['id']}", headers={"Authorization": f"Bearer {viewer_token}"})
    assert resp.status_code == 404
