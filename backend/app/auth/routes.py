from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.auth import jwt, security
from app.auth.schemas import Token, UserCreate, UserLogin, UserResponse, Role

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user
    
    Args:
        user_data: User registration data
        db: Database session
    
    Returns:
        Created user object
    
    Raises:
        HTTPException: If user already exists
    """
    # TODO: Replace with actual user model
    # from app.users.models import User
    # 
    # # Check if user already exists
    # existing_user = db.query(User).filter(User.email == user_data.email).first()
    # if existing_user:
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="Email already registered"
    #     )
    # 
    # # Create new user
    # hashed_password = security.get_password_hash(user_data.password)
    # new_user = User(
    #     email=user_data.email,
    #     hashed_password=hashed_password,
    #     full_name=user_data.full_name
    # )
    # db.add(new_user)
    # db.commit()
    # db.refresh(new_user)
    # return new_user
    
    # Placeholder response
    return {
        "id": 1,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "is_active": True
    }


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login and get access token
    
    Args:
        form_data: OAuth2 password request form (username=email, password)
        db: Database session
    
    Returns:
        Access token
    
    Raises:
        HTTPException: If credentials are invalid
    """
    # TODO: Replace with actual user model
    # from app.users.models import User
    # 
    # # Find user by email (OAuth2PasswordRequestForm uses 'username' field for email)
    # user = db.query(User).filter(User.email == form_data.username).first()
    # 
    # if not user or not security.verify_password(form_data.password, user.hashed_password):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Incorrect email or password",
    #         headers={"WWW-Authenticate": "Bearer"},
    #     )
    # 
    # # Create access token
    # access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    # access_token = jwt.create_access_token(
    #     data={"sub": user.email}, expires_delta=access_token_expires
    # )
    # 
    # return {"access_token": access_token, "token_type": "bearer"}
    
    # Placeholder - for testing, accept any credentials
    # In production, remove this and use the commented code above
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.create_access_token(
        data={"sub": form_data.username, "role": Role.USER.value},
        expires_delta=access_token_expires,
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login/json", response_model=Token)
def login_json(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login using JSON body (alternative to OAuth2 form)
    
    Args:
        user_data: User login data (email and password)
        db: Database session
    
    Returns:
        Access token
    
    Raises:
        HTTPException: If credentials are invalid
    """
    # TODO: Replace with actual user model
    # from app.users.models import User
    # 
    # user = db.query(User).filter(User.email == user_data.email).first()
    # 
    # if not user or not security.verify_password(user_data.password, user.hashed_password):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Incorrect email or password",
    #         headers={"WWW-Authenticate": "Bearer"},
    #     )
    # 
    # access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    # access_token = jwt.create_access_token(
    #     data={"sub": user.email}, expires_delta=access_token_expires
    # )
    # 
    # return {"access_token": access_token, "token_type": "bearer"}
    
    # Placeholder - for testing
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = jwt.create_access_token(
        data={"sub": user_data.email, "role": Role.USER.value},
        expires_delta=access_token_expires,
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
