from fastapi import APIRouter

from packages import views

router = APIRouter(prefix="/packages", tags=["packages"])

router.add_api_route("", views.list_packages, methods=["GET"])
router.add_api_route("", views.create_package, methods=["POST"], status_code=201)
router.add_api_route("/{package_id}", views.get_package, methods=["GET"])
router.add_api_route("/{package_id}", views.update_package, methods=["PUT"])