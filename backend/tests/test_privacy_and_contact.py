import time

from tests.conftest import register_and_login, create_profile, approve_profile


def test_contact_hidden_until_connected(client, unique_email):
    a_token = register_and_login(client, f"a-{unique_email}")
    create_profile(client, a_token, "Contact Seeker", "male")

    b_email = f"b-{unique_email}"
    b_token = register_and_login(client, b_email)
    client.put("/api/auth/phone", json={"phone": "+919876500099"}, headers={"Authorization": f"Bearer {b_token}"})
    b_profile = create_profile(client, b_token, "Contact Owner", "female", contact_visible="connections_only")
    approve_profile(client, b_profile["id"])

    resp = client.get(f"/api/profiles/{b_profile['id']}", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.json()["revealed_phone"] is None

    # Accept an interest to become connected, then contact should reveal.
    interest = client.post("/api/interests", json={"to_profile_id": b_profile["id"]}, headers={"Authorization": f"Bearer {a_token}"}).json()
    client.post(f"/api/interests/{interest['id']}/accept", headers={"Authorization": f"Bearer {b_token}"})

    resp = client.get(f"/api/profiles/{b_profile['id']}", headers={"Authorization": f"Bearer {a_token}"})
    assert resp.json()["revealed_phone"] == "+919876500099"


def test_hidden_profile_excluded_from_search(client, unique_email):
    male_token = register_and_login(client, f"a-{unique_email}")
    create_profile(client, male_token, "Search Male", "male")

    female_token = register_and_login(client, f"b-{unique_email}")
    female_profile = create_profile(client, female_token, "Hidden Female", "female", is_hidden=True)
    approve_profile(client, female_profile["id"])

    time.sleep(1)
    resp = client.post("/api/search/profiles", json={"page": 1, "page_size": 20}, headers={"Authorization": f"Bearer {male_token}"})
    names = [r["full_name"] for r in resp.json()["results"]]
    assert "Hidden Female" not in names
