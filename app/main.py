"""
AI Hyperlocal Helper Backend
Main FastAPI Application
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Database
from app.routes.admin_routes import router as admin_router
from app.routes.auth_routes import router as auth_router
from app.routes.booking_routes import router as booking_router
from app.routes.helper_routes import router as helper_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context manager."""

    print("Starting AI Hyperlocal Helper Backend...")
    is_connected = await Database.connect()
    if not is_connected:
        print("MongoDB is unavailable. API started in degraded mode.")
    print("Application startup complete")

    yield

    print("Shutting down application...")
    await Database.disconnect()
    print("Application shutdown complete")


app = FastAPI(
    title=settings.app_name,
    description="AI-powered hyperlocal helper platform for daily and instant help services",
    version=settings.app_version,
    lifespan=lifespan,
    debug=settings.debug,
)

app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(booking_router)
app.include_router(helper_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""

    return {
        "message": "AI Hyperlocal Helper Backend Running",
        "app_name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint."""

    try:
        db = Database.get_db()
        await db.client.admin.command("ping")

        return {
            "status": "healthy",
            "service": settings.app_name,
            "version": settings.app_version,
            "database": "connected",
        }
    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "service": settings.app_name,
                "error": str(exc),
            },
        )


@app.get("/api/test", tags=["Test"])
async def test_route():
    """Test endpoint to verify API is working."""

    return {
        "message": "API is working correctly",
        "timestamp": None,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
