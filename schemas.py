from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from models import BookingStatus


# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    
    class Config:
        orm_mode = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# Booking schemas
class BookingBase(BaseModel):
    title: str
    start_datetime: datetime
    end_datetime: datetime
    status: Optional[BookingStatus] = BookingStatus.PENDING


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    title: Optional[str] = None
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    status: Optional[BookingStatus] = None


class BookingResponse(BookingBase):
    id: int
    user_id: int
    
    class Config:
        orm_mode = True


class BookingListResponse(BaseModel):
    id: int
    title: str
    start_datetime: datetime
    end_datetime: datetime
    status: BookingStatus
    
    class Config:
        orm_mode = True

