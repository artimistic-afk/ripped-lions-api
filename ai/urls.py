from fastapi import APIRouter

from ai import views

router = APIRouter(prefix="/ai", tags=["AI"])

router.add_api_route(
    "/insights",
    views.insights,
    methods=["GET"],
    summary="Monthly insights",
    description="The AI explains one month's real numbers in a few bullet points.",
)