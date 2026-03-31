from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def build_recipe(
    name: str,
    temperature: float = 20.0,
    duration_days: int = 14,
    recipe_id: str | None = None,
) -> dict:
    return {
        "id": recipe_id,
        "name": name,
        "batch_size": 20,
        "batch_size_unit": "l",
        "fermentation": {
            "steps": [
                {
                    "day_start": 0,
                    "day_end": duration_days - 1,
                    "temperature": temperature,
                    "temperature_unit": "C",
                }
            ]
        },
        "ingredients": {
            "malts": [],
            "hops": [],
            "yeasts": [],
        },
    }


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())
