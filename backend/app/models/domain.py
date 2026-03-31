from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


VolumeUnit = Literal["l"]
TemperatureUnit = Literal["C"]


class FermentationStep(BaseModel):
    day_start: int = Field(ge=0)
    day_end: int = Field(ge=0)
    temperature: float
    temperature_unit: TemperatureUnit = "C"


class FermentationProfile(BaseModel):
    steps: list[FermentationStep] = Field(min_length=1)


class IngredientItem(BaseModel):
    name: str = Field(min_length=1)
    amount: float = Field(ge=0)
    unit: str = Field(min_length=1)


class IngredientSet(BaseModel):
    malts: list[IngredientItem] = Field(default_factory=list)
    hops: list[IngredientItem] = Field(default_factory=list)
    yeasts: list[IngredientItem] = Field(default_factory=list)


class Recipe(BaseModel):
    id: str | None = None
    name: str = Field(min_length=1)
    batch_size: float = Field(gt=0)
    batch_size_unit: VolumeUnit = "l"
    fermentation: FermentationProfile
    ingredients: IngredientSet = Field(default_factory=IngredientSet)


class ChamberInput(BaseModel):
    id: int = Field(ge=1)
    capacity: int = Field(ge=1)


class ScheduleEntry(BaseModel):
    recipe_name: str = Field(min_length=1)
    chamber_id: int = Field(ge=1)
    start_day: int = Field(ge=0)
    end_day: int = Field(ge=0)
    temperature: float
    temperature_unit: TemperatureUnit = "C"


class PlanResult(BaseModel):
    schedule: list[ScheduleEntry] = Field(default_factory=list)
    events: list[dict] = Field(default_factory=list)
