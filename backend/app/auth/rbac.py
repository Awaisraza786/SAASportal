from typing import Iterable, Optional

from fastapi import Depends, HTTPException, status

from app.auth.dependencies import get_current_active_user


class RoleChecker:
    """
    Reusable RBAC helper that can be used as a dependency on routes.

    Example:
        from fastapi import Depends
        from app.auth.rbac import Role, require_roles

        @app.get("/admin", dependencies=[Depends(require_roles(Role.ADMIN))])
        async def admin_only():
            return {"message": "admin access"}
    """

    def __init__(self, allowed_roles: Iterable[str]) -> None:
        self.allowed_roles = set(allowed_roles)

    async def __call__(self, current_user=Depends(get_current_active_user)):
        """
        Check that the current user has one of the allowed roles.

        This expects the current_user object (or token data) to expose a
        "role" attribute or dict key. When you implement a real User model,
        make sure it has a compatible "role" field.
        """
        role: Optional[str] = None

        # Support both dict-like and attribute-like access
        if isinstance(current_user, dict):
            role = current_user.get("role")
        else:
            role = getattr(current_user, "role", None)

        if role is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Role not assigned",
            )

        if role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return current_user


def require_roles(*roles: str) -> RoleChecker:
    """
    Convenience factory to create a RoleChecker.

    Usage:
        @app.get("/admin")
        async def admin_dashboard(
            current_user = Depends(require_roles("admin")),
        ):
            return {"user": current_user}
    """

    return RoleChecker(roles)

