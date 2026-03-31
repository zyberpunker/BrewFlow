from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.models.api import PlanRequest, PlanResponse
from app.planner import PlanningError, generate_plan

router = APIRouter(tags=["planning"])


@router.post("/plan", response_model=PlanResponse)
def create_plan(request: PlanRequest) -> PlanResponse:
    try:
        plan = generate_plan(request.recipes, request.chambers)
    except PlanningError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return PlanResponse(plan=plan)
