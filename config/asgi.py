from fastapi import FastAPI

from config.settings import settings
from config.urls import api_router

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(api_router)


@app.get("/health")
def health():
    return {"status": "ok"}