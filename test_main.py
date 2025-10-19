import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from main import app
from database import get_db, Base
from models import User, Booking
from auth import get_password_hash

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_booking_api.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="function")
def setup_database():
    """Set up test database for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user_data():
    return {
        "email": "test@example.com",
        "password": "testpassword123"
    }

@pytest.fixture
def test_booking_data():
    return {
        "title": "Test Meeting",
        "start_datetime": (datetime.now() + timedelta(hours=1)).isoformat(),
        "end_datetime": (datetime.now() + timedelta(hours=2)).isoformat(),
        "status": "pending"
    }

@pytest.fixture
def auth_headers(setup_database, test_user_data):
    """Create a user and return auth headers."""
    # Register user
    response = client.post("/auth/register", json=test_user_data)
    assert response.status_code == 201
    
    # Login
    response = client.post("/auth/login", json=test_user_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}

class TestAuth:
    def test_register_success(self, setup_database, test_user_data):
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert "id" in data
        assert "password" not in data

    def test_register_duplicate_email(self, setup_database, test_user_data):
        # Register first user
        client.post("/auth/register", json=test_user_data)
        
        # Try to register with same email
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_login_success(self, setup_database, test_user_data):
        # Register user first
        client.post("/auth/register", json=test_user_data)
        
        # Login
        response = client.post("/auth/login", json=test_user_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, setup_database, test_user_data):
        # Register user first
        client.post("/auth/register", json=test_user_data)
        
        # Login with wrong password
        response = client.post("/auth/login", json={
            "email": test_user_data["email"],
            "password": "wrongpassword"
        })
        assert response.status_code == 401

class TestBookings:
    def test_create_booking_success(self, setup_database, auth_headers, test_booking_data):
        response = client.post("/bookings/", json=test_booking_data, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == test_booking_data["title"]
        assert data["status"] == test_booking_data["status"]
        assert "id" in data
        assert "user_id" in data

    def test_create_booking_invalid_datetime(self, setup_database, auth_headers):
        invalid_booking = {
            "title": "Test Meeting",
            "start_datetime": (datetime.now() + timedelta(hours=2)).isoformat(),
            "end_datetime": (datetime.now() + timedelta(hours=1)).isoformat(),  # End before start
            "status": "pending"
        }
        response = client.post("/bookings/", json=invalid_booking, headers=auth_headers)
        assert response.status_code == 400
        assert "Start datetime must be before end datetime" in response.json()["detail"]

    def test_create_booking_overlap(self, setup_database, auth_headers):
        # Create first booking
        booking1 = {
            "title": "Meeting 1",
            "start_datetime": (datetime.now() + timedelta(hours=1)).isoformat(),
            "end_datetime": (datetime.now() + timedelta(hours=2)).isoformat(),
            "status": "pending"
        }
        response = client.post("/bookings/", json=booking1, headers=auth_headers)
        assert response.status_code == 201
        
        # Try to create overlapping booking
        booking2 = {
            "title": "Meeting 2",
            "start_datetime": (datetime.now() + timedelta(hours=1, minutes=30)).isoformat(),
            "end_datetime": (datetime.now() + timedelta(hours=2, minutes=30)).isoformat(),
            "status": "pending"
        }
        response = client.post("/bookings/", json=booking2, headers=auth_headers)
        assert response.status_code == 400
        assert "overlaps with an existing booking" in response.json()["detail"]

    def test_get_bookings(self, setup_database, auth_headers, test_booking_data):
        # Create a booking
        client.post("/bookings/", json=test_booking_data, headers=auth_headers)
        
        # Get all bookings
        response = client.get("/bookings/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == test_booking_data["title"]

    def test_get_booking_by_id(self, setup_database, auth_headers, test_booking_data):
        # Create a booking
        response = client.post("/bookings/", json=test_booking_data, headers=auth_headers)
        booking_id = response.json()["id"]
        
        # Get specific booking
        response = client.get(f"/bookings/{booking_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == booking_id
        assert data["title"] == test_booking_data["title"]

    def test_get_booking_not_found(self, setup_database, auth_headers):
        response = client.get("/bookings/999", headers=auth_headers)
        assert response.status_code == 404

    def test_update_booking(self, setup_database, auth_headers, test_booking_data):
        # Create a booking
        response = client.post("/bookings/", json=test_booking_data, headers=auth_headers)
        booking_id = response.json()["id"]
        
        # Update booking
        update_data = {"title": "Updated Meeting"}
        response = client.put(f"/bookings/{booking_id}", json=update_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Meeting"

    def test_delete_booking(self, setup_database, auth_headers, test_booking_data):
        # Create a booking
        response = client.post("/bookings/", json=test_booking_data, headers=auth_headers)
        booking_id = response.json()["id"]
        
        # Delete booking
        response = client.delete(f"/bookings/{booking_id}", headers=auth_headers)
        assert response.status_code == 204
        
        # Verify booking is deleted
        response = client.get(f"/bookings/{booking_id}", headers=auth_headers)
        assert response.status_code == 404

    def test_unauthorized_access(self, setup_database, test_booking_data):
        """Test that endpoints require authentication."""
        response = client.get("/bookings/")
        assert response.status_code == 403
        
        response = client.post("/bookings/", json=test_booking_data)
        assert response.status_code == 403

    def test_user_cannot_access_other_user_bookings(self, setup_database, test_booking_data):
        """Test that users can only access their own bookings."""
        # Create two users
        user1_data = {"email": "user1@example.com", "password": "password123"}
        user2_data = {"email": "user2@example.com", "password": "password123"}
        
        # Register both users
        client.post("/auth/register", json=user1_data)
        client.post("/auth/register", json=user2_data)
        
        # Login as user1
        response = client.post("/auth/login", json=user1_data)
        user1_token = response.json()["access_token"]
        user1_headers = {"Authorization": f"Bearer {user1_token}"}
        
        # Login as user2
        response = client.post("/auth/login", json=user2_data)
        user2_token = response.json()["access_token"]
        user2_headers = {"Authorization": f"Bearer {user2_token}"}
        
        # User1 creates a booking
        response = client.post("/bookings/", json=test_booking_data, headers=user1_headers)
        booking_id = response.json()["id"]
        
        # User2 tries to access user1's booking
        response = client.get(f"/bookings/{booking_id}", headers=user2_headers)
        assert response.status_code == 404

class TestRoot:
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data

