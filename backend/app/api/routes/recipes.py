from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.models.api import RecipeImportResponse
from app.services import BrewfatherImportError, parse_brewfather_export

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("/import", response_model=RecipeImportResponse)
def import_recipes(payload: dict[str, Any]) -> RecipeImportResponse:
    try:
        recipes = parse_brewfather_export(payload)
    except BrewfatherImportError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RecipeImportResponse(imported_count=len(recipes), recipes=recipes)
