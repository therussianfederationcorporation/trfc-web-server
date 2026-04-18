from __future__ import annotations

from fastapi.testclient import TestClient


def test_submit_form_open_route(client: TestClient) -> None:
    payload = {
        "form_name": "contact",
        "fields": {
            "name": "Ada",
            "message": "Hello",
            "count": 3,
            "extra": {"nested": True},
        },
    }
    response = client.post("/forms/submit", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["form_name"] == "contact"
    assert "created_at" in data


def test_submit_form_empty_fields(client: TestClient) -> None:
    response = client.post("/forms/submit", json={})
    assert response.status_code == 201
    assert response.json()["form_name"] is None
