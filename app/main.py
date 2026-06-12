from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.features.recommendations.router import router as recommendations_router

app = FastAPI(
    title=settings.app_name,
    description="REST API for calculating TaniCheck harvest-quality price recommendations.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


app.include_router(recommendations_router, prefix="/api/v1")
