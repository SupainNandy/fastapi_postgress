from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.jwtHelper import (
    create_access_token,
    create_refresh_token,
    verify_refresh_token,
)
from app.core.security import verify_password
from app.models.user import User
from app.schemas.api import ApiResponse
from app.schemas.user import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    UserResponseDto,
)

auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# 1. Login Endpoint
@auth_router.post("/login", response_model=LoginResponse)
def login_user(login_request: LoginRequest, db: Session = Depends(get_db)):
    # 1. User dhoondhein by email
    user = db.query(User).filter(User.email == login_request.email).first()

    # 2. Check user exists & verify password
    if not user or not verify_password(login_request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Email or Password"
        )

    # 3. Create Access & Refresh Tokens
    token_data = {
        "userId": user.id,
        "email": user.email,
        "sub": str(user.id)
    }

    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserResponseDto.model_validate(user)
    )


# 2. Refresh Token Endpoint (Naya access token lene ke liye)
@auth_router.post("/refresh", response_model=ApiResponse)
def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    # 1. Verify refresh token
    payload = verify_refresh_token(request.refresh_token)

    user_id = payload.get("userId")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token payload"
        )

    # 2. Check if user still exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists"
        )

    # 3. Generate brand new Access Token
    new_access_token = create_access_token(data={
        "userId": user.id,
        "email": user.email,
        "sub": str(user.id)
    })

    return ApiResponse(
        status="success",
        message="Access token refreshed successfully",
        data={
            "access_token": new_access_token,
            "token_type": "bearer"
        }
    )
