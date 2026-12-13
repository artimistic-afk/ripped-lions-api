from fastapi import APIRouter

from reports import views

router = APIRouter(prefix="/reports", tags=["Reports"])

router.add_api_route("/dashboard", views.dashboard, methods=["GET"])
router.add_api_route("/monthly", views.monthly, methods=["GET"])
router.add_api_route("/profit-loss", views.profit_loss, methods=["GET"])
router.add_api_route("/yearly", views.yearly, methods=["GET"])
router.add_api_route("/due", views.due, methods=["GET"])
router.add_api_route("/stats", views.stats, methods=["GET"])