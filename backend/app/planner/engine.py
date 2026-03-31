from __future__ import annotations

from dataclasses import dataclass, field

from app.models.domain import ChamberInput, PlanResult, Recipe, ScheduleEntry


class PlanningError(ValueError):
    """Raised when a valid schedule cannot be produced from the input."""


@dataclass
class ChamberState:
    chamber: ChamberInput
    entries: list[ScheduleEntry] = field(default_factory=list)


def generate_plan(recipes: list[Recipe], chambers: list[ChamberInput]) -> PlanResult:
    if not recipes:
        raise PlanningError("At least one recipe is required to generate a plan.")
    if not chambers:
        raise PlanningError("At least one chamber is required to generate a plan.")

    chamber_states = [ChamberState(chamber=chamber) for chamber in sorted(chambers, key=lambda item: item.id)]
    sorted_recipes = sorted(recipes, key=lambda recipe: ((recipe.id or ""), recipe.name))

    schedule: list[ScheduleEntry] = []
    for recipe in sorted_recipes:
        chamber_state, start_day = _select_slot(recipe, chamber_states)
        entry = _build_schedule_entry(recipe, chamber_state.chamber.id, start_day)
        chamber_state.entries.append(entry)
        chamber_state.entries.sort(key=lambda item: (item.start_day, item.end_day, item.recipe_name))
        schedule.append(entry)

    return PlanResult(
        schedule=sorted(schedule, key=lambda item: (item.start_day, item.chamber_id, item.recipe_name)),
        events=[],
    )


def _select_slot(recipe: Recipe, chamber_states: list[ChamberState]) -> tuple[ChamberState, int]:
    recipe_duration = _recipe_duration(recipe)
    if recipe_duration <= 0:
        raise PlanningError(f"Recipe '{recipe.name}' has an invalid fermentation duration.")

    candidates: list[tuple[int, int, ChamberState]] = []
    for state in chamber_states:
        start_day = _find_earliest_start_day(recipe, state)
        candidates.append((start_day, state.chamber.id, state))

    if not candidates:
        raise PlanningError(f"Could not allocate recipe '{recipe.name}' to any chamber.")

    _, _, selected_state = min(candidates, key=lambda item: (item[0], item[1]))
    return selected_state, _find_earliest_start_day(recipe, selected_state)


def _find_earliest_start_day(recipe: Recipe, state: ChamberState) -> int:
    recipe_duration = _recipe_duration(recipe)
    search_limit = _search_limit(recipe, state)
    for start_day in range(search_limit + 1):
        end_day = start_day + recipe_duration - 1
        if _slot_is_valid(recipe, state, start_day, end_day):
            return start_day
    raise PlanningError(f"Could not find capacity for recipe '{recipe.name}' in chamber {state.chamber.id}.")


def _slot_is_valid(recipe: Recipe, state: ChamberState, start_day: int, end_day: int) -> bool:
    for day in range(start_day, end_day + 1):
        overlapping_entries = [entry for entry in state.entries if entry.start_day <= day <= entry.end_day]
        if len(overlapping_entries) >= state.chamber.capacity:
            return False

        for entry in overlapping_entries:
            recipe_temperature = _temperature_for_day(recipe, day - start_day)
            existing_temperature = entry.temperature
            if existing_temperature != recipe_temperature:
                return False

    return True


def _search_limit(recipe: Recipe, state: ChamberState) -> int:
    if not state.entries:
        return 0
    latest_end = max(entry.end_day for entry in state.entries)
    return latest_end + _recipe_duration(recipe) + 1


def _build_schedule_entry(recipe: Recipe, chamber_id: int, start_day: int) -> ScheduleEntry:
    end_day = start_day + _recipe_duration(recipe) - 1
    return ScheduleEntry(
        recipe_name=recipe.name,
        chamber_id=chamber_id,
        start_day=start_day,
        end_day=end_day,
        temperature=_recipe_temperature(recipe),
    )


def _recipe_duration(recipe: Recipe) -> int:
    return max(step.day_end for step in recipe.fermentation.steps) + 1


def _recipe_temperature(recipe: Recipe) -> float:
    return recipe.fermentation.steps[0].temperature


def _temperature_for_day(recipe: Recipe, relative_day: int) -> float:
    for step in recipe.fermentation.steps:
        if step.day_start <= relative_day <= step.day_end:
            return step.temperature
    raise PlanningError(f"Recipe '{recipe.name}' is missing a fermentation temperature for day {relative_day}.")
