from fastapi import FastAPI

app = FastAPI(title="Ripped Lions API", version="0.1.0")

@app.get("/health")
def health():
    return{"status":"ok"}
