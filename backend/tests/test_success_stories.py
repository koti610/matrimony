from tests.conftest import register_and_login, admin_token


def test_public_list_only_shows_published(client):
    resp = client.get("/api/success-stories")
    assert resp.status_code == 200
    assert all(s["is_published"] for s in resp.json())


def test_non_admin_cannot_manage_stories(client, unique_email):
    token = register_and_login(client, unique_email)
    resp = client.get("/api/admin/success-stories", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403


def test_admin_create_and_delete_story(client):
    admin = admin_token(client)
    headers = {"Authorization": f"Bearer {admin}"}

    resp = client.post("/api/admin/success-stories", json={
        "couple_names": "Test Couple", "story_text": "They met here.", "city": "Hyderabad",
    }, headers=headers)
    assert resp.status_code == 201
    story = resp.json()
    assert story["is_sample"] is False

    public = client.get("/api/success-stories").json()
    assert any(s["id"] == story["id"] for s in public)

    resp = client.delete(f"/api/admin/success-stories/{story['id']}", headers=headers)
    assert resp.status_code == 204
    public = client.get("/api/success-stories").json()
    assert not any(s["id"] == story["id"] for s in public)
