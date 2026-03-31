from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.models.api import PlanListResponse, PlanRequest, PlanResponse, StoredPlanResponse
from app.planner import PlanningError
from app.services.container import get_plan_service
from app.services.plan_service import PlanService

router = APIRouter(tags=["planning"])


@router.post("/plan", response_model=PlanResponse)
def create_plan(
    request: PlanRequest,
    plan_service: PlanService = Depends(get_plan_service),
) -> PlanResponse:
    try:
        plan_id, plan = plan_service.create_plan(request.recipes, request.chambers)
    except PlanningError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return PlanResponse(plan_id=plan_id, plan=plan)


@router.get("/plans", response_model=PlanListResponse)
def list_plans(
    plan_service: PlanService = Depends(get_plan_service),
) -> PlanListResponse:
    stored_plans = [
        StoredPlanResponse(plan_id=plan_id, plan=plan)
        for plan_id, plan in plan_service.list_plans()
    ]
    return PlanListResponse(plans=stored_plans)


@router.get("/plans/{plan_id}", response_model=StoredPlanResponse)
def get_plan(
    plan_id: str,
    plan_service: PlanService = Depends(get_plan_service),
) -> StoredPlanResponse:
    plan = plan_service.get_plan(plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")
    return StoredPlanResponse(plan_id=plan_id, plan=plan)
