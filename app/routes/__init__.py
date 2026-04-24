"""Routes package."""

from app.routes.admin_routes import router as admin_router
from app.routes.auth_routes import router as auth_router
from app.routes.booking_routes import router as booking_router
from app.routes.helper_routes import router as helper_router

__all__ = ["admin_router", "auth_router", "helper_router", "booking_router"]
