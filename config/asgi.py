from fastapi import FastAPI
from fastapi.responses import JSONResponse

from config.database import database_is_up
from config.settings import settings
from config.urls import api_router

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(api_router)


@app.get("/health")
def health():
    """Is the API up, and can it reach the database?"""
    if database_is_up():
        return {"status": "ok", "database": "ok"}
    return JSONResponse(
        status_code=503,
        content={"status": "error", "database": "unreachable"},
    )