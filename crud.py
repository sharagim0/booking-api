from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from typing import List, Optional
from models import User, Booking, BookingStatus
from schemas import UserCreate, BookingCreate, BookingUpdate
from auth import get_password_hash


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user: UserCreate) -> User:
    """Create a new user."""
    hashed_password = get_password_hash(user.password)
    db_user = User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_bookings(db: Session, user_id: int) -> List[Booking]:
    """Get all bookings for a user."""
    return db.query(Booking).filter(Booking.user_id == user_id).all()


def get_booking(db: Session, booking_id: int, user_id: int) -> Optional[Booking]:
    """Get a specific booking by ID for a user."""
    return db.query(Booking).filter(
        and_(Booking.id == booking_id, Booking.user_id == user_id)
    ).first()


def create_booking(db: Session, booking: BookingCreate, user_id: int) -> Booking:
    """Create a new booking."""
    db_booking = Booking(**booking.dict(), user_id=user_id)
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking


def update_booking(
    db: Session, 
    booking_id: int, 
    user_id: int, 
    booking_update: BookingUpdate
) -> Optional[Booking]:
    """Update a booking."""
    db_booking = get_booking(db, booking_id, user_id)
    if not db_booking:
        return None
    
    update_data = booking_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_booking, field, value)
    
    db.commit()
    db.refresh(db_booking)
    return db_booking


def delete_booking(db: Session, booking_id: int, user_id: int) -> bool:
    """Delete a booking."""
    db_booking = get_booking(db, booking_id, user_id)
    if not db_booking:
        return False
    
    db.delete(db_booking)
    db.commit()
    return True


def check_booking_overlap(
    db: Session, 
    user_id: int, 
    start_datetime: datetime, 
    end_datetime: datetime,
    exclude_booking_id: Optional[int] = None
) -> bool:
    """Check if a booking overlaps with existing bookings for the same user."""
    query = db.query(Booking).filter(
        and_(
            Booking.user_id == user_id,
            Booking.status != BookingStatus.CANCELLED,
            or_(
                # New booking starts during existing booking
                and_(
                    Booking.start_datetime <= start_datetime,
                    Booking.end_datetime > start_datetime
                ),
                # New booking ends during existing booking
                and_(
                    Booking.start_datetime < end_datetime,
                    Booking.end_datetime >= end_datetime
                ),
                # New booking completely contains existing booking
                and_(
                    Booking.start_datetime >= start_datetime,
                    Booking.end_datetime <= end_datetime
                ),
                # Existing booking completely contains new booking
                and_(
                    Booking.start_datetime <= start_datetime,
                    Booking.end_datetime >= end_datetime
                )
            )
        )
    )
    
    if exclude_booking_id:
        query = query.filter(Booking.id != exclude_booking_id)
    
    return query.first() is not None

