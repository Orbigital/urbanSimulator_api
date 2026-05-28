from pydantic import BaseModel, EmailStr
from typing import Optional

class UserRegisterInput(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: Optional[str] = None

class UserLoginInput(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str