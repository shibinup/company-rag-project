
from fastapi import APIRouter

from app.api.routes  import health,ingest,retrieve

api_router = APIRouter()

api_router.include_router(
    health.router,
    tags=["Health"]
)

api_router.include_router(
    ingest.router,
    tags=["ingest"]
)

api_router.include_router(
    retrieve.router,
    tags=["retrieve"]
)

