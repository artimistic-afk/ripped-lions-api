from fastapi import APIRouter, Depends

from ai.urls import router as ai_router
from expenses.urls import router as expenses_router
from members.urls import router as members_router
from packages.urls import router as packages_router
from payments.urls import router as payments_router
from reports.urls import router as reports_router
from supplements.urls import router as supplements_router
from users.auth import get_current_user
from users.urls import auth_router, users_router

api_router = APIRouter(prefix="/api/v1")

# Public: no login needed
api_router.include_router(auth_router)

# Everything below needs a valid login token
protected = APIRouter(dependencies=[Depends(get_current_user)])
protected.include_router(members_router)
protected.include_router(packages_router)
protected.include_router(payments_router)
protected.include_router(expenses_router)
protected.include_router(supplements_router)
protected.include_router(reports_router)
protected.include_router(ai_router)
protected.include_router(users_router)
api_router.include_router(protected)