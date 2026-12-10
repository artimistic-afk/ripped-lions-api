from fastapi import APIRouter, Depends

from users import views
from users.auth import require_owner

# Public: anyone may try to log in
auth_router = APIRouter(prefix="/auth", tags=["Login"])
auth_router.add_api_route(
    "/login",
    views.login,
    methods=["POST"],
    summary="Log in",
    description="Username + password -> a token. "
    "Send it as: Authorization: Bearer <token>",
)
auth_router.add_api_route(
    "/me", views.me, methods=["GET"], summary="Who am I (needs a login)"
)

# Owner only: managing staff accounts
users_router = APIRouter(
    prefix="/users", tags=["Users"], dependencies=[Depends(require_owner)]
)
users_router.add_api_route(
    "", views.list_users, methods=["GET"], summary="List users (owner only)"
)
users_router.add_api_route(
    "",
    views.create_user,
    methods=["POST"],
    status_code=201,
    summary="Add a user (owner only)",
)
users_router.add_api_route(
    "/{username}",
    views.update_user,
    methods=["PUT"],
    summary="Edit a user: name, password, role, on/off (owner only)",
)