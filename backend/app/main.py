from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.auth import Role, require_roles
from app.auth.dependencies import get_current_active_user
from app.auth.routes import router as auth_router
from app.core.config import settings
from app.core.database import Base, engine, get_db
from app.utils.vetting_routes import router as vetting_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

# Include routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(vetting_router, prefix=settings.API_V1_STR)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-test")
def test_db(db: Session = Depends(get_db)):
    """Test database connection"""
    try:
        # Simple query to test database connection
        from sqlalchemy import text

        db.execute(text("SELECT 1"))
        return {"status": "ok", "message": "Database connection successful"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get(f"{settings.API_V1_STR}/users/me")
def read_users_me(current_user=Depends(get_current_active_user)):
    """
    Get current authenticated user information
    Protected route - requires valid JWT token
    """
    return current_user


@app.get(f"{settings.API_V1_STR}/admin/dashboard")
def admin_dashboard(
    current_user=Depends(require_roles(Role.ADMIN.value)),
):
    """
    Example admin-only endpoint.

    Requires JWT token with role \"admin\".
    """
    return {
        "message": "Welcome to the admin dashboard",
        "user": {"email": current_user.email, "role": current_user.role},
    }
