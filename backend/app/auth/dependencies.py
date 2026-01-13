from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.auth.jwt import verify_token
from app.auth.schemas import TokenData

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Dependency to get the current authenticated user from JWT token
    
    Args:
        token: JWT token from Authorization header
        db: Database session
    
    Returns:
        User object if token is valid
    
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception
    
    email = payload.get("sub")
    role = payload.get("role")
    if email is None:
        raise credentials_exception

    token_data = TokenData(email=email, role=role)
    
    # TODO: Replace with actual user model query
    # from app.users.models import User
    # user = db.query(User).filter(User.email == token_data.email).first()
    # if user is None:
    #     raise credentials_exception
    # return user
    
    # For now, return token data
    return token_data


async def get_current_active_user(
    current_user = Depends(get_current_user)
):
    """
    Dependency to get the current active user
    
    Args:
        current_user: Current user from get_current_user dependency
    
    Returns:
        Active user object
    
    Raises:
        HTTPException: If user is inactive
    """
    # TODO: Check if user is active
    # if not current_user.is_active:
    #     raise HTTPException(status_code=400, detail="Inactive user")
    return current_user
