"""Aggregate all API v1 routers."""

from fastapi import APIRouter

from app.api.v1 import admin, auth, dashboard, detections, health, images, videos

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(images.router)
api_router.include_router(videos.router)
api_router.include_router(detections.router)
api_router.include_router(dashboard.router)
api_router.include_router(admin.router)
