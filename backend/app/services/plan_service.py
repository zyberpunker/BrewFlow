from __future__ import annotations

from app.models.domain import ChamberInput, PlanResult, Recipe
from app.planner import generate_plan
from app.repositories import InMemoryPlanRepository


class PlanService:
    def __init__(self, repository: InMemoryPlanRepository) -> None:
        self._repository = repository

    def create_plan(self, recipes: list[Recipe], chambers: list[ChamberInput]) -> tuple[str, PlanResult]:
        plan = generate_plan(recipes, chambers)
        return self._repository.save(plan)

    def list_plans(self) -> list[tuple[str, PlanResult]]:
        return self._repository.list_all()

    def get_plan(self, plan_id: str) -> PlanResult | None:
        return self._repository.get(plan_id)
