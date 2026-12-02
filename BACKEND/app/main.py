"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.api.history import router as history_router
from app.api.profile import router as profile_router
from app.api.settings import router as settings_router
from app.api.upload import router as upload_router
from app.core.config import settings
from app.database.database import init_db


# Validate startup configuration and initialize database tables
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.validate_runtime_config()
    init_db()
    yield


# Create FastAPI application instance
app = FastAPI(
    title="Zentora Workspace API",
    version="1.0.0",
    description="Backend API for Zentora Workspace.",
    lifespan=lifespan,
)

# Restrict cross-origin requests to explicit frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Register API routers
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(history_router)
app.include_router(profile_router)
app.include_router(upload_router)
app.include_router(settings_router)
app.include_router(admin_router)


# Return API status message
@app.get("/")
def root():
    return {
        "message": "Zentora Workspace API is running.",
        "version": "1.0.0",
    }


# Return service health check
@app.get("/health")
def health():
    return {"status": "healthy"}
