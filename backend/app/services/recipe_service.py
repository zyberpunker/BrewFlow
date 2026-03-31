from __future__ import annotations

from typing import Any

from app.models.domain import Recipe
from app.repositories import InMemoryRecipeRepository
from app.services.brewfather import parse_brewfather_export


class RecipeService:
    def __init__(self, repository: InMemoryRecipeRepository) -> None:
        self._repository = repository

    def import_brewfather_recipes(self, payload: dict[str, Any]) -> list[Recipe]:
        recipes = parse_brewfather_export(payload)
        return self._repository.save_many(recipes)

    def list_recipes(self) -> list[Recipe]:
        return self._repository.list_all()
