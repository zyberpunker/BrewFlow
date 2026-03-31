from __future__ import annotations

from collections import OrderedDict
from uuid import uuid4

from app.models.domain import PlanResult, Recipe


class InMemoryRecipeRepository:
    def __init__(self) -> None:
        self._recipes: OrderedDict[str, Recipe] = OrderedDict()

    def save_many(self, recipes: list[Recipe]) -> list[Recipe]:
        stored_recipes: list[Recipe] = []
        for recipe in recipes:
            recipe_id = recipe.id or str(uuid4())
            stored_recipe = recipe.model_copy(update={"id": recipe_id})
            self._recipes[recipe_id] = stored_recipe
            stored_recipes.append(stored_recipe)
        return stored_recipes

    def list_all(self) -> list[Recipe]:
        return list(self._recipes.values())


class InMemoryPlanRepository:
    def __init__(self) -> None:
        self._plans: OrderedDict[str, PlanResult] = OrderedDict()

    def save(self, plan: PlanResult) -> tuple[str, PlanResult]:
        plan_id = str(uuid4())
        self._plans[plan_id] = plan
        return plan_id, plan

    def list_all(self) -> list[tuple[str, PlanResult]]:
        return list(self._plans.items())

    def get(self, plan_id: str) -> PlanResult | None:
        return self._plans.get(plan_id)
