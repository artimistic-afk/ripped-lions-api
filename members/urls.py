from fastapi import APIRouter

from members import views

router = APIRouter(prefix="/members", tags=["Members"])

router.add_api_route("", views.list_members, methods=["GET"])
router.add_api_route("", views.create_member, methods=["POST"], status_code=201)
router.add_api_route(
    "/{member_id}",
    views.get_member,
    methods=["GET"],
    summary="Get a member by ID.",
    description="Retrieve details of a specific member by their ID.",
)
router.add_api_route("/{member_id}", views.update_member, methods=["PUT"])
router.add_api_route(
    "/{member_id}", views.deactivate_member, methods=["DELETE"], status_code=204
)