from fastapi import APIRouter

from expenses.urls import router as expenses_router
from members.urls import router as members_router
from packages.urls import router as packages_router
from supplements.urls import router as supplements_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(members_router)
api_router.include_router(packages_router)
api_router.include_router(expenses_router)
api_router.include_router(supplements_router)