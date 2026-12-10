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

router.add_api_route(
    "/reminder/{member_id}",
    views.reminder,
    methods=["POST"],
    summary="Renewal message",
    description="The AI writes a WhatsApp renewal reminder for one member.",
)

router.add_api_route(
    "/ask",
    views.ask,
    methods=["POST"],
    summary="Ask your data (agent)",
    description="Ask a question in plain English. The AI picks read-only tools, "
    "runs them on the real data, and answers.",
)