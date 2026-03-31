from __future__ import annotations

from fastapi import Request

from app.repositories import InMemoryPlanRepository, InMemoryRecipeRepository
from app.services.plan_service import PlanService
from app.services.recipe_service import RecipeService


class ServiceContainer:
    def __init__(self) -> None:
        recipe_repository = InMemoryRecipeRepository()
        plan_repository = InMemoryPlanRepository()

        self.recipe_service = RecipeService(recipe_repository)
        self.plan_service = PlanService(plan_repository)


def create_service_container() -> ServiceContainer:
    return ServiceContainer()


def get_recipe_service(request: Request) -> RecipeService:
    container: ServiceContainer = request.app.state.service_container
    return container.recipe_service


def get_plan_service(request: Request) -> PlanService:
    container: ServiceContainer = request.app.state.service_container
    return container.plan_service
