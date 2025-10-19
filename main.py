from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from database import get_db, engine
from models import Base, User, Booking
from schemas import (
    UserCreate, UserResponse, Token, BookingCreate, 
    BookingUpdate, BookingResponse, BookingListResponse
)
from auth import get_password_hash, verify_password, create_access_token, get_current_user
from crud import (
    get_user_by_email, create_user, get_user_bookings, 
    get_booking, create_booking, update_booking, 
    delete_booking, check_booking_overlap
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Booking API",
    description="A REST API for managing bookings with JWT authentication",
    version="1.0.0"
)

security = HTTPBearer()


@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if user already exists
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    db_user = create_user(db=db, user=user)
    return db_user


@app.post("/auth/login", response_model=Token)
async def login(user: UserCreate, db: Session = Depends(get_db)):
    """Login and return JWT token."""
    # Authenticate user
    db_user = get_user_by_email(db, email=user.email)
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/bookings/", response_model=List[BookingListResponse])
async def get_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all bookings for the current user."""
    bookings = get_user_bookings(db, user_id=current_user.id)
    return bookings


@app.post("/bookings/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking_endpoint(
    booking: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new booking."""
    # Validate datetime
    if booking.start_datetime >= booking.end_datetime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start datetime must be before end datetime"
        )
    
    # Check for overlapping bookings
    if check_booking_overlap(
        db, 
        current_user.id, 
        booking.start_datetime, 
        booking.end_datetime
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking overlaps with an existing booking"
        )
    
    # Create booking
    db_booking = create_booking(db=db, booking=booking, user_id=current_user.id)
    return db_booking


@app.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking_endpoint(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific booking by ID."""
    booking = get_booking(db, booking_id=booking_id, user_id=current_user.id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    return booking


@app.put("/bookings/{booking_id}", response_model=BookingResponse)
async def update_booking_endpoint(
    booking_id: int,
    booking_update: BookingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a booking."""
    # Get existing booking
    existing_booking = get_booking(db, booking_id=booking_id, user_id=current_user.id)
    if not existing_booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Prepare update data
    update_data = booking_update.dict(exclude_unset=True)
    
    # Validate datetime if being updated
    start_datetime = update_data.get('start_datetime', existing_booking.start_datetime)
    end_datetime = update_data.get('end_datetime', existing_booking.end_datetime)
    
    if start_datetime >= end_datetime:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start datetime must be before end datetime"
        )
    
    # Check for overlapping bookings (excluding current booking)
    if check_booking_overlap(
        db, 
        current_user.id, 
        start_datetime, 
        end_datetime,
        exclude_booking_id=booking_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Updated booking would overlap with an existing booking"
        )
    
    # Update booking
    updated_booking = update_booking(
        db, booking_id=booking_id, user_id=current_user.id, booking_update=booking_update
    )
    return updated_booking


@app.delete("/bookings/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking_endpoint(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a booking."""
    success = delete_booking(db, booking_id=booking_id, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Booking API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

