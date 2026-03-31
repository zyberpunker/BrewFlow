from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_healthcheck() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recipes_import_returns_parsed_recipes() -> None:
    client = TestClient(app)

    response = client.post(
        "/recipes/import",
        json={
            "recipes": [
                {
                    "name": "API Pale Ale",
                    "batchSize": 20,
                    "hops": [{"name": "Mosaic", "amount": 50, "unit": "g"}],
                }
            ]
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["imported_count"] == 1
    assert body["recipes"][0]["name"] == "API Pale Ale"
    assert body["recipes"][0]["fermentation"]["steps"][0]["temperature"] == 20.0


def test_recipes_import_rejects_invalid_payload() -> None:
    client = TestClient(app)

    response = client.post("/recipes/import", json={"recipes": [{"batchSize": 20}]})

    assert response.status_code == 400
    assert "Missing required string field: name" in response.json()["detail"]


def test_plan_route_returns_schedule() -> None:
    client = TestClient(app)

    response = client.post(
        "/plan",
        json={
            "recipes": [
                {
                    "id": "1",
                    "name": "API IPA",
                    "batch_size": 20,
                    "batch_size_unit": "l",
                    "fermentation": {
                        "steps": [
                            {
                                "day_start": 0,
                                "day_end": 4,
                                "temperature": 18,
                                "temperature_unit": "C",
                            }
                        ]
                    },
                    "ingredients": {"malts": [], "hops": [], "yeasts": []},
                }
            ],
            "chambers": [{"id": 1, "capacity": 1}],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["plan"]["schedule"][0]["recipe_name"] == "API IPA"
    assert body["plan"]["schedule"][0]["chamber_id"] == 1


def test_plan_route_validates_request_body() -> None:
    client = TestClient(app)

    response = client.post("/plan", json={"recipes": [], "chambers": []})

    assert response.status_code == 422
