from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import hash_password
from app.models.user import User
from app.schemas.api import ApiResponse
from app.schemas.user import UserCreateRequestDto, UserResponseDto, UserUpdateRequestDto

users_router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# 1. Create a new user (Uniqueness check purely based on Email)
@users_router.post("/", status_code=status.HTTP_201_CREATED, response_model=ApiResponse)
def create_user(user_dto: UserCreateRequestDto, db: Session = Depends(get_db)):
    # Primary uniqueness check on Email and Username (both are unique in DB)
    existing_user = db.query(User).filter(User.email == user_dto.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{user_dto.email}' already exists"
        )

    existing_username = db.query(User).filter(User.username == user_dto.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Username '{user_dto.username}' is already taken"
        )

    # Hash the password
    hashed_pwd = hash_password(user_dto.password)

    new_user = User(
        username=user_dto.username,
        email=user_dto.email,
        password=hashed_pwd
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    user_data = UserResponseDto.model_validate(new_user).model_dump(mode="json")

    return ApiResponse(
        status="success",
        message="User created successfully",
        data={"user": user_data}
    )


# 2. Get all users
@users_router.get("/", response_model=ApiResponse)
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    users_data = [
        UserResponseDto.model_validate(u).model_dump(mode="json")
        for u in users
    ]
    return ApiResponse(
        status="success",
        message="Users retrieved successfully",
        data={"users": users_data}
    )


# 3. Get user by Email
@users_router.get("/{email}", response_model=ApiResponse)
def get_user_by_email(email: EmailStr, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email '{email}' not found"
        )
    user_data = UserResponseDto.model_validate(user).model_dump(mode="json")
    return ApiResponse(
        status="success",
        message="User retrieved successfully",
        data={"user": user_data}
    )


# 4. Update user by Email
@users_router.put("/{email}", response_model=ApiResponse)
def update_user_by_email(
    email: EmailStr, 
    update_dto: UserUpdateRequestDto, 
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email '{email}' not found"
        )

    # Update username if provided (check uniqueness)
    if update_dto.username and update_dto.username != user.username:
        username_exists = db.query(User).filter(User.username == update_dto.username).first()
        if username_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Username '{update_dto.username}' is already taken"
            )
        user.username = update_dto.username

    # Update email if provided (check if the new email is already taken by someone else)
    if update_dto.email and update_dto.email != user.email:
        email_exists = db.query(User).filter(User.email == update_dto.email).first()
        if email_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{update_dto.email}' is already taken"
            )
        user.email = update_dto.email

    # Update password if provided
    if update_dto.password:
        user.password = hash_password(update_dto.password)

    db.commit()
    db.refresh(user)

    user_data = UserResponseDto.model_validate(user).model_dump(mode="json")
    return ApiResponse(
        status="success",
        message="User updated successfully",
        data={"user": user_data}
    )


# 5. Delete user by Email
@users_router.delete("/{email}", response_model=ApiResponse)
def delete_user_by_email(email: EmailStr, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with email '{email}' not found"
        )

    db.delete(user)
    db.commit()

    return ApiResponse(
        status="success",
        message="User deleted successfully",
        data={"email": email}
    )
