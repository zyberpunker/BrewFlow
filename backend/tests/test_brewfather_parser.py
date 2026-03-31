from __future__ import annotations

import pytest

from app.services import BrewfatherImportError, parse_brewfather_export


def test_parse_brewfather_export_maps_recipe_fields() -> None:
    payload = {
        "recipes": [
            {
                "_id": "r1",
                "name": "House IPA",
                "batchSize": 20,
                "fermentationProfile": {
                    "steps": [
                        {"days": 5, "temp": 18},
                        {"days": 2, "temp": 20},
                    ]
                },
                "fermentables": [{"name": "Pale Malt", "amount": 5.0, "unit": "kg"}],
                "hops": [{"name": "Citra", "amount": 100, "unit": "g"}],
                "yeasts": [{"name": "US-05", "amount": 1, "unit": "pack"}],
            }
        ]
    }

    recipes = parse_brewfather_export(payload)

    assert len(recipes) == 1
    recipe = recipes[0]
    assert recipe.id == "r1"
    assert recipe.name == "House IPA"
    assert recipe.batch_size == 20
    assert len(recipe.fermentation.steps) == 2
    assert recipe.fermentation.steps[0].day_start == 0
    assert recipe.fermentation.steps[0].day_end == 4
    assert recipe.fermentation.steps[1].day_start == 5
    assert recipe.fermentation.steps[1].day_end == 6
    assert recipe.ingredients.hops[0].name == "Citra"


def test_parse_brewfather_export_applies_default_fermentation_profile() -> None:
    payload = {"recipes": [{"name": "Simple Ale", "batchSize": 19}]}

    recipes = parse_brewfather_export(payload)

    assert len(recipes) == 1
    assert recipes[0].fermentation.steps[0].day_start == 0
    assert recipes[0].fermentation.steps[0].day_end == 13
    assert recipes[0].fermentation.steps[0].temperature == 20.0


def test_parse_brewfather_export_rejects_invalid_payload() -> None:
    with pytest.raises(BrewfatherImportError, match="Missing required string field: name"):
        parse_brewfather_export({"recipes": [{"batchSize": 20}]})
