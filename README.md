# Booking API

A REST API for managing bookings with JWT authentication, built with FastAPI and SQLAlchemy.

## 🚀 Features

- **JWT Authentication**: Secure user registration and login
- **CRUD Operations**: Full Create, Read, Update, Delete for bookings
- **Overlap Prevention**: Prevents overlapping bookings for the same user
- **Input Validation**: Comprehensive validation using Pydantic
- **Auto-generated Documentation**: Interactive API docs with Swagger UI
- **Database Migrations**: Alembic for database schema management
- **Comprehensive Tests**: Full test coverage with pytest

## 📋 Requirements

- Python 3.8+
- FastAPI 0.104.1
- SQLAlchemy 2.0.23
- SQLite (default) or PostgreSQL (production)

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd booking-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Database Migrations
```bash
alembic upgrade head
```

### 5. Start the Server
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, you can access:

- **Interactive API Docs (Swagger)**: http://localhost:8000/docs
- **Alternative API Docs (ReDoc)**: http://localhost:8000/redoc

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication. To access protected endpoints:

1. Register a new user
2. Login to get an access token
3. Include the token in the Authorization header: `Bearer <your-token>`

## 📡 API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token

### Bookings
- `GET /bookings/` - Get all bookings for the current user
- `POST /bookings/` - Create a new booking
- `GET /bookings/{id}` - Get a specific booking
- `PUT /bookings/{id}` - Update a booking
- `DELETE /bookings/{id}` - Delete a booking

## 🧪 Testing

Run the test suite:
```bash
pytest test_main.py -v
```

Run with coverage:
```bash
pytest test_main.py --cov=. --cov-report=html
```

## 📝 Example Usage

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### 3. Create a Booking
```bash
curl -X POST "http://localhost:8000/bookings/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "title": "Team Meeting",
    "start_datetime": "2024-01-15T10:00:00",
    "end_datetime": "2024-01-15T11:00:00",
    "status": "pending"
  }'
```

### 4. Get All Bookings
```bash
curl -X GET "http://localhost:8000/bookings/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 5. Update a Booking
```bash
curl -X PUT "http://localhost:8000/bookings/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "title": "Updated Meeting",
    "status": "confirmed"
  }'
```

### 6. Delete a Booking
```bash
curl -X DELETE "http://localhost:8000/bookings/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 🗄️ Database Models

### User
- `id`: Primary key
- `email`: Unique email address
- `hashed_password`: Bcrypt hashed password

### Booking
- `id`: Primary key
- `user_id`: Foreign key to User
- `title`: Booking title
- `start_datetime`: Start time
- `end_datetime`: End time
- `status`: Booking status (pending, confirmed, cancelled)

## 🔒 Security Features

- **Password Hashing**: Bcrypt for secure password storage
- **JWT Tokens**: Secure authentication with configurable expiration
- **Input Validation**: Pydantic models for request validation
- **Overlap Prevention**: Prevents double-booking for the same user
- **User Isolation**: Users can only access their own bookings

## 🚀 Deployment

### Using Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables
For production, set these environment variables:
- `SECRET_KEY`: JWT secret key
- `DATABASE_URL`: Database connection string
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time

## 📊 Database Migrations

### Create a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migrations
```bash
alembic downgrade -1
```

## 🧪 Testing with Postman

Import the provided `postman_collection.json` into Postman for easy API testing.

## 📈 Performance Considerations

- Database indexes on frequently queried fields
- JWT token expiration for security
- Input validation to prevent invalid data
- Overlap checking to prevent conflicts

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:
1. Check the API documentation at `/docs`
2. Review the test cases for examples
3. Ensure all dependencies are installed
4. Check that the database is properly configured

## 🎯 Future Enhancements

- User roles and permissions
- Email notifications for bookings
- Calendar integration
- Recurring bookings
- Booking approval workflow
- Multi-tenant support
- Rate limiting
- Caching for better performance

---

**Happy Booking!** 🎉

