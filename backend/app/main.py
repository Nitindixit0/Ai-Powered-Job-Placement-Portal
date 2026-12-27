from fastapi import FastAPI

from app.api.v1.router import api_router

app = FastAPI(
    title="AI-Powered Job & Placement Portal",
    description=(
        "A full-stack job and placement platform "
        "for students, recruiters, and administrators."
    ),
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "AI-Powered Job & Placement Portal API is running."
    }