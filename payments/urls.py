from fastapi import APIRouter

from payments import views

router = APIRouter(prefix="/payments", tags=["Payments"])

router.add_api_route("", views.list_payments, methods=["GET"])
router.add_api_route("", views.record_payment, methods=["POST"], status_code=201)
router.add_api_route("/next-receipt", views.next_receipt, methods=["GET"])
router.add_api_route("/status/{member_id}", views.member_status, methods=["GET"])
router.add_api_route("/{payment_id}", views.get_payment, methods=["GET"])
router.add_api_route("/{payment_id}", views.update_payment, methods=["PUT"])
router.add_api_route(
    "/{payment_id}", views.delete_payment, methods=["DELETE"], status_code=204
)