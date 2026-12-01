from fastapi import APIRouter, HTTPException, Request, status

from app.core.database import is_database_ready
from app.schemas.health import HealthResponse


router = APIRouter(tags=["health"])


@router.get(
    "/health",
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "Database unavailable"}},
)
def health(request: Request) -> HealthResponse:
    if not is_database_ready(request.app.state.engine):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable",
        )

    return HealthResponse()
