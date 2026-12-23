from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.artists import router as artists_router

app = FastAPI(
    title="Labedisco API",
    description="Music discovery and analytics platform.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
    expose_headers=["X-Cache"],
)

app.include_router(artists_router)


@app.get("/", tags=["System"])
async def root():
    return {
        "name": "Labedisco API",
        "version": "0.1.0",
        "status": "online",
    }


@app.get("/api/v1/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "service": "labedisco-backend",
    }
