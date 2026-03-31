from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models.domain import (
    FermentationProfile,
    FermentationStep,
    IngredientItem,
    IngredientSet,
    Recipe,
)


DEFAULT_FERMENTATION_TEMPERATURE = 20.0
DEFAULT_FERMENTATION_DURATION_DAYS = 14


class BrewfatherImportError(ValueError):
    """Raised when Brewfather payload parsing fails."""


@dataclass(frozen=True)
class BrewfatherParser:
    default_temperature: float = DEFAULT_FERMENTATION_TEMPERATURE
    default_duration_days: int = DEFAULT_FERMENTATION_DURATION_DAYS

    def parse_export(self, payload: Any) -> list[Recipe]:
        recipe_payloads = self._extract_recipe_payloads(payload)
        recipes = [self._parse_recipe(recipe_payload) for recipe_payload in recipe_payloads]
        if not recipes:
            raise BrewfatherImportError("Brewfather export did not contain any recipes.")
        return recipes

    def _extract_recipe_payloads(self, payload: Any) -> list[dict[str, Any]]:
        if isinstance(payload, list):
            if not all(isinstance(item, dict) for item in payload):
                raise BrewfatherImportError("Brewfather export list must only contain recipe objects.")
            return payload

        if not isinstance(payload, dict):
            raise BrewfatherImportError("Brewfather export must be a JSON object or array.")

        for key in ("recipes", "data", "items"):
            value = payload.get(key)
            if isinstance(value, list):
                if not all(isinstance(item, dict) for item in value):
                    raise BrewfatherImportError(f"'{key}' must only contain recipe objects.")
                return value

        return [payload]

    def _parse_recipe(self, payload: dict[str, Any]) -> Recipe:
        name = self._require_string(payload, ("name",))
        batch_size = self._require_positive_number(payload, ("batchSize", "batch_size", "batch_size_l"))

        fermentation = self._parse_fermentation_profile(payload)
        ingredients = IngredientSet(
            malts=self._parse_ingredients(payload.get("fermentables", [])),
            hops=self._parse_ingredients(payload.get("hops", [])),
            yeasts=self._parse_ingredients(payload.get("yeasts", [])),
        )

        return Recipe(
            id=self._optional_string(payload, ("_id", "id")),
            name=name,
            batch_size=batch_size,
            fermentation=fermentation,
            ingredients=ingredients,
        )

    def _parse_fermentation_profile(self, payload: dict[str, Any]) -> FermentationProfile:
        raw_profile = payload.get("fermentation") or payload.get("fermentationProfile") or {}

        if not isinstance(raw_profile, dict):
            raise BrewfatherImportError("Fermentation profile must be an object when present.")

        raw_steps = raw_profile.get("steps") or raw_profile.get("schedule") or []
        if not raw_steps:
            return self._default_fermentation_profile()

        if not isinstance(raw_steps, list):
            raise BrewfatherImportError("Fermentation steps must be provided as an array.")

        steps: list[FermentationStep] = []
        current_day = 0
        for raw_step in raw_steps:
            if not isinstance(raw_step, dict):
                raise BrewfatherImportError("Each fermentation step must be an object.")

            duration = self._optional_number(raw_step, ("days", "duration", "length"))
            if duration is None:
                start_day = self._require_non_negative_number(raw_step, ("day", "day_start", "startDay"))
                end_day = self._require_non_negative_number(raw_step, ("day_end", "endDay"))
            else:
                start_day = self._optional_number(raw_step, ("day", "day_start", "startDay"))
                if start_day is None:
                    start_day = current_day
                end_day = start_day + int(duration) - 1

            temperature = self._require_number(raw_step, ("temp", "temperature"))
            if end_day < start_day:
                raise BrewfatherImportError("Fermentation step end day must be greater than or equal to start day.")

            steps.append(
                FermentationStep(
                    day_start=int(start_day),
                    day_end=int(end_day),
                    temperature=temperature,
                )
            )
            current_day = int(end_day) + 1

        return FermentationProfile(steps=steps)

    def _default_fermentation_profile(self) -> FermentationProfile:
        return FermentationProfile(
            steps=[
                FermentationStep(
                    day_start=0,
                    day_end=self.default_duration_days - 1,
                    temperature=self.default_temperature,
                )
            ]
        )

    def _parse_ingredients(self, items: Any) -> list[IngredientItem]:
        if items is None:
            return []
        if not isinstance(items, list):
            raise BrewfatherImportError("Ingredient lists must be arrays.")

        parsed_items: list[IngredientItem] = []
        for item in items:
            if not isinstance(item, dict):
                raise BrewfatherImportError("Ingredient entries must be objects.")

            name = self._require_string(item, ("name",))
            amount = self._require_non_negative_number(item, ("amount", "inventory", "qty"))
            unit = self._first_present_string(item, ("unit", "displayUnit")) or "unknown"
            parsed_items.append(IngredientItem(name=name, amount=amount, unit=unit))

        return parsed_items

    def _require_string(self, payload: dict[str, Any], keys: tuple[str, ...]) -> str:
        value = self._first_present_string(payload, keys)
        if value is None:
            joined_keys = ", ".join(keys)
            raise BrewfatherImportError(f"Missing required string field: {joined_keys}")
        return value

    def _optional_string(self, payload: dict[str, Any], keys: tuple[str, ...]) -> str | None:
        return self._first_present_string(payload, keys)

    def _first_present_string(self, payload: dict[str, Any], keys: tuple[str, ...]) -> str | None:
        for key in keys:
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        return None

    def _require_positive_number(self, payload: dict[str, Any], keys: tuple[str, ...]) -> float:
        value = self._require_number(payload, keys)
        if value <= 0:
            joined_keys = ", ".join(keys)
            raise BrewfatherImportError(f"Field must be greater than zero: {joined_keys}")
        return value

    def _require_non_negative_number(self, payload: dict[str, Any], keys: tuple[str, ...]) -> float:
        value = self._require_number(payload, keys)
        if value < 0:
            joined_keys = ", ".join(keys)
            raise BrewfatherImportError(f"Field must be non-negative: {joined_keys}")
        return value

    def _optional_number(self, payload: dict[str, Any], keys: tuple[str, ...]) -> float | None:
        for key in keys:
            value = payload.get(key)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                return float(value)
        return None

    def _require_number(self, payload: dict[str, Any], keys: tuple[str, ...]) -> float:
        value = self._optional_number(payload, keys)
        if value is None:
            joined_keys = ", ".join(keys)
            raise BrewfatherImportError(f"Missing required numeric field: {joined_keys}")
        return value


def parse_brewfather_export(payload: Any) -> list[Recipe]:
    return BrewfatherParser().parse_export(payload)
