from fastapi import APIRouter

from expenses.urls import router as expenses_router
from members.urls import router as members_router
from packages.urls import router as packages_router
from payments.urls import router as payments_router
from supplements.urls import router as supplements_router
from reports.urls import router as reports_router
from ai.urls import router as ai_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(members_router)
api_router.include_router(packages_router)
api_router.include_router(payments_router)
api_router.include_router(expenses_router)
api_router.include_router(supplements_router)
api_router.include_router(reports_router)
api_router.include_router(ai_router)