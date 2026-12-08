from fastapi import APIRouter

from expenses import views

router = APIRouter(prefix="/expenses", tags=["Expenses"])

router.add_api_route("", views.list_expenses, methods=["GET"])
router.add_api_route("", views.create_expense, methods=["POST"], status_code=201)
router.add_api_route("/{expense_id}", views.get_expense, methods=["GET"])
router.add_api_route("/{expense_id}", views.update_expense, methods=["PUT"])
router.add_api_route(
    "/{expense_id}", views.delete_expense, methods=["DELETE"], status_code=204
)