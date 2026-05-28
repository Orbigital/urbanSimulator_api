# src/routes/auth-routes.py
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas.authSchema import UserRegisterInput, UserLoginInput, TokenResponse
from src.middleware.auth import get_current_user
from src.database.db import get_db

from src.controllers.authController import register_user, login_user, get_profile_info

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegisterInput, db: AsyncSession = Depends(get_db)):
    return await register_user(user_data, db)

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLoginInput, db: AsyncSession = Depends(get_db)):
    return await login_user(credentials, db)

@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return get_profile_info(current_user)