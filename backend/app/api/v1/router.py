"""API v1 router aggregation"""

from fastapi import APIRouter

from app.api.v1.endpoints import tasks, chat


api_router = APIRouter()

# Include task routes
api_router.include_router(tasks.router, tags=["tasks"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
