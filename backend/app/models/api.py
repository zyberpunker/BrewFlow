from __future__ import annotations

from pydantic import BaseModel, Field

from app.models.domain import ChamberInput, PlanResult, Recipe


class RecipeImportRequest(BaseModel):
    source: str = Field(default="brewfather", min_length=1)
    recipes: list[Recipe] = Field(min_length=1)


class RecipeImportResponse(BaseModel):
    imported_count: int = Field(ge=0)
    recipes: list[Recipe] = Field(default_factory=list)


class RecipeListResponse(BaseModel):
    recipes: list[Recipe] = Field(default_factory=list)


class PlanRequest(BaseModel):
    recipes: list[Recipe] = Field(min_length=1)
    chambers: list[ChamberInput] = Field(min_length=1)


class StoredPlanResponse(BaseModel):
    plan_id: str = Field(min_length=1)
    plan: PlanResult


class PlanResponse(BaseModel):
    plan_id: str = Field(min_length=1)
    plan: PlanResult


class PlanListResponse(BaseModel):
    plans: list[StoredPlanResponse] = Field(default_factory=list)
