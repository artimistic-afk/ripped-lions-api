from fastapi import APIRouter

from supplements import views

router = APIRouter(prefix="/supplements", tags=["Supplements"])

router.add_api_route("/products", views.list_products, methods=["GET"])
router.add_api_route(
    "/products", views.create_product, methods=["POST"], status_code=201
)
router.add_api_route("/products/{product_id}", views.update_product, methods=["PUT"])
router.add_api_route("/sales", views.list_sales, methods=["GET"])
router.add_api_route("/sales", views.record_sale, methods=["POST"], status_code=201)
router.add_api_route(
    "/sales/{sale_id}", views.delete_sale, methods=["DELETE"], status_code=204
)