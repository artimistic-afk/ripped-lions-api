from fastapi import APIRouter

from members import views

router = APIRouter(prefix="/members", tags=["members"])
router.add_api_route("", views.list_members, methods=["GET"], summary="List all members.", description="List all numbers (empty until the database is connected.)")

router.add_api_route("", views.create_member, methods=["POST"], status_code=201)