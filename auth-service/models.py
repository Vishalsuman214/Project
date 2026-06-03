from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from beanie import Document
from pymongo import IndexModel, ASCENDING
import uuid

class User(Document):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    password_hash: str
    is_email_verified: bool = False
    is_verified: bool = False
    profile_picture: Optional[str] = None
    bio: Optional[str] = None
    email_credentials: Optional[str] = None
    app_password: Optional[str] = None

    # OTP fields
    otp_code: Optional[str] = None
    otp_expiry: Optional[datetime] = None
    otp_attempts: int = 0

    # Password reset
    reset_token: Optional[str] = None
    reset_token_expiry: Optional[datetime] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("email", ASCENDING)], unique=True),
            IndexModel([("id", ASCENDING)], unique=True),
        ]

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

# Pydantic models for API requests/responses
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: str

class TokenData(BaseModel):
    user_id: str
    email: str

class OTPRequest(BaseModel):
    email: EmailStr

class OTPVerify(BaseModel):
    email: EmailStr
    otp_code: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordReset(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)

class UserProfile(BaseModel):
    email: EmailStr
    profile_picture: Optional[str]
    bio: Optional[str]

class EmailCredentials(BaseModel):
    email: str
    app_password: str
