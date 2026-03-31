from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.plans import router as planning_router
from app.api.routes.recipes import router as recipe_router
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
    )
    app.include_router(health_router)
    app.include_router(recipe_router)
    app.include_router(planning_router)
    return app


app = create_app()
