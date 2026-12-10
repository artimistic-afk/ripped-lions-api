from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from config.database import database_is_up
from config.settings import settings
from config.urls import api_router

tags_metadata = [
    {"name": "Members", "description": "Add, find, edit and deactivate gym members."},
    {"name": "Packages", "description": "Membership plans: Standard and Premium."},
    {"name": "Expenses", "description": "Monthly costs: rent, electricity, salaries."},
]
app = FastAPI(title=settings.app_name, version="0.1.0", openapi_tags=tags_metadata)
app.include_router(api_router)

# Let the React app (another address) call this API from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    """Is the API up, and can it reach the database?"""
    if database_is_up():
        return {"status": "ok", "database": "ok"}
    return JSONResponse(
        status_code=503,
        content={"status": "error", "database": "unreachable"},
    )