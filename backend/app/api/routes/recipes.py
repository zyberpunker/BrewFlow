from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.api import RecipeImportResponse, RecipeListResponse
from app.services import BrewfatherImportError
from app.services.container import get_recipe_service
from app.services.recipe_service import RecipeService

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("/import", response_model=RecipeImportResponse)
def import_recipes(
    payload: dict[str, Any],
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeImportResponse:
    try:
        recipes = recipe_service.import_brewfather_recipes(payload)
    except BrewfatherImportError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RecipeImportResponse(imported_count=len(recipes), recipes=recipes)


@router.get("", response_model=RecipeListResponse)
def list_recipes(
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeListResponse:
    return RecipeListResponse(recipes=recipe_service.list_recipes())
