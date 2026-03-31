from __future__ import annotations

from fastapi.testclient import TestClient

def test_healthcheck(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recipes_import_returns_parsed_recipes(client: TestClient) -> None:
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


def test_recipes_list_returns_imported_recipes(client: TestClient) -> None:
    client.post("/recipes/import", json={"recipes": [{"name": "List Ale", "batchSize": 20}]})

    response = client.get("/recipes")

    assert response.status_code == 200
    assert response.json()["recipes"] == [
        {
            "id": response.json()["recipes"][0]["id"],
            "name": "List Ale",
            "batch_size": 20.0,
            "batch_size_unit": "l",
            "fermentation": {
                "steps": [
                    {
                        "day_start": 0,
                        "day_end": 13,
                        "temperature": 20.0,
                        "temperature_unit": "C",
                    }
                ]
            },
            "ingredients": {"malts": [], "hops": [], "yeasts": []},
        }
    ]


def test_recipes_import_rejects_invalid_payload(client: TestClient) -> None:
    response = client.post("/recipes/import", json={"recipes": [{"batchSize": 20}]})

    assert response.status_code == 400
    assert "Missing required string field: name" in response.json()["detail"]


def test_plan_route_returns_schedule(client: TestClient) -> None:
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
    assert body["plan_id"]
    assert body["plan"]["schedule"][0]["recipe_name"] == "API IPA"
    assert body["plan"]["schedule"][0]["chamber_id"] == 1


def test_plan_routes_store_and_return_plan(client: TestClient) -> None:
    create_response = client.post(
        "/plan",
        json={
            "recipes": [
                {
                    "id": "2",
                    "name": "Stored Plan Ale",
                    "batch_size": 20,
                    "batch_size_unit": "l",
                    "fermentation": {
                        "steps": [
                            {
                                "day_start": 0,
                                "day_end": 2,
                                "temperature": 19,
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

    plan_id = create_response.json()["plan_id"]
    list_response = client.get("/plans")
    get_response = client.get(f"/plans/{plan_id}")

    assert list_response.status_code == 200
    assert list_response.json()["plans"] == [get_response.json()]
    assert get_response.status_code == 200
    assert get_response.json()["plan_id"] == plan_id


def test_get_plan_returns_404_for_unknown_plan(client: TestClient) -> None:
    response = client.get("/plans/does-not-exist")

    assert response.status_code == 404


def test_plan_route_validates_request_body(client: TestClient) -> None:
    response = client.post("/plan", json={"recipes": [], "chambers": []})

    assert response.status_code == 422
