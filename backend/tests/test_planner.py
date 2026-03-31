from __future__ import annotations

import pytest

from app.models.domain import ChamberInput, Recipe
from app.planner import PlanningError, generate_plan


def build_recipe(
    name: str,
    temperature: float = 20.0,
    duration_days: int = 7,
    recipe_id: str | None = None,
) -> Recipe:
    return Recipe.model_validate(
        {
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
            "ingredients": {"malts": [], "hops": [], "yeasts": []},
        }
    )


def test_generate_plan_is_deterministic() -> None:
    recipes = [
        build_recipe("B Recipe", temperature=18, recipe_id="2"),
        build_recipe("A Recipe", temperature=18, recipe_id="1"),
    ]
    chambers = [ChamberInput(id=1, capacity=1), ChamberInput(id=2, capacity=1)]

    plan_one = generate_plan(recipes, chambers)
    plan_two = generate_plan(recipes, chambers)

    assert plan_one.model_dump() == plan_two.model_dump()


def test_generate_plan_respects_capacity_by_delaying_recipe() -> None:
    recipes = [
        build_recipe("Ale One", temperature=18, duration_days=5, recipe_id="1"),
        build_recipe("Ale Two", temperature=18, duration_days=5, recipe_id="2"),
    ]
    chambers = [ChamberInput(id=1, capacity=1)]

    plan = generate_plan(recipes, chambers)

    assert len(plan.schedule) == 2
    assert plan.schedule[0].chamber_id == 1
    assert plan.schedule[0].start_day == 0
    assert plan.schedule[1].start_day == 5


def test_generate_plan_separates_temperature_conflicts() -> None:
    recipes = [
        build_recipe("Cold Lager", temperature=10, duration_days=4, recipe_id="1"),
        build_recipe("Warm Ale", temperature=20, duration_days=4, recipe_id="2"),
    ]
    chambers = [ChamberInput(id=1, capacity=2), ChamberInput(id=2, capacity=2)]

    plan = generate_plan(recipes, chambers)

    assert len(plan.schedule) == 2
    assert {entry.chamber_id for entry in plan.schedule} == {1, 2}


def test_generate_plan_requires_input() -> None:
    with pytest.raises(PlanningError, match="At least one recipe is required"):
        generate_plan([], [ChamberInput(id=1, capacity=1)])
