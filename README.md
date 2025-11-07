# HackOulu 2.0 - Setup Instructions (Modular Version)

## Project Structure

```
/
├── main.py                          # Application entry point
├── requirements.txt                 # Python dependencies
├── .env                            # Environment variables
├── app/
│   ├── __init__.py                 # Makes app a package
│   ├── config.py                   # Configuration settings
│   ├── database.py                 # Database connection
│   ├── models.py                   # Database models
│   ├── schemas.py                  # Pydantic schemas
│   ├── security.py                 # Security utilities
│   ├── dependencies.py             # FastAPI dependencies
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py                 # Authentication routes
│   │   └── dashboard.py            # Dashboard routes
│   └── services/
│       ├── __init__.py
│       └── user_service.py         # User business logic
├── static/
│   ├── styles.css                  # CSS styles
│   └── script.js                   # JavaScript
└── templates/
    ├── index.html                  # Login/Register page
    └── dashboard.html              # Dashboard page
```

## Architecture Overview

### Modular Components

1. **main.py** - Application entry point
   - Initializes FastAPI app
   - Mounts static files
   - Includes routers
   - Creates database tables

2. **app/config.py** - Configuration management
   - Environment variables
   - Application settings
   - Uses Pydantic Settings

3. **app/database.py** - Database setup
   - SQLAlchemy engine
   - Session management
   - Database dependency

4. **app/models.py** - Database models
   - SQLAlchemy ORM models
   - User model definition

5. **app/schemas.py** - Data validation
   - Pydantic schemas
   - Request/response models
   - Email validation

6. **app/security.py** - Security utilities
   - Password hashing
   - JWT token creation/validation
   - Authentication helpers

7. **app/dependencies.py** - FastAPI dependencies
   - Current user retrieval
   - Authentication requirements
   - Reusable dependencies

8. **app/services/user_service.py** - Business logic
   - User CRUD operations
   - User authentication
   - Clean separation of concerns

9. **app/routes/auth.py** - Authentication routes
   - Login endpoint
   - Register endpoint
   - Logout endpoint
   - Index page

10. **app/routes/dashboard.py** - Protected routes
    - Dashboard page
    - Future game routes

## Prerequisites

- Python 3.8+
- PostgreSQL (or MySQL)
- pip

## Installation Steps

### 1. Clone/Create Project Directory

```bash
mkdir HackOuluCriM2025
cd HackOuluCriM2025
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Database

#### For PostgreSQL:

```bash
# Create database
createdb hackoulu_db

# Or using psql
psql -U postgres
CREATE DATABASE hackoulu_db;
\q
```

#### For MySQL:

```bash
# Create database
mysql -u root -p
CREATE DATABASE hackoulu_db;
EXIT;
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory:

```env
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost/hackoulu_db
# For MySQL: DATABASE_URL=mysql+pymysql://user:password@localhost/hackoulu_db

# Security (Generate with: python -c "import secrets; print(secrets.token_hex(32))")
SECRET_KEY=your-generated-secret-key-here
```


### 7. Run the Application

```bash
# From the root directory
fastapi run

# Or using uvicorn with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 9. Access the Application

Open your browser and navigate to:
```
http://localhost:8000
```


## Adding New Features

### Add a New Route

1. Create new file in `app/routes/`:
```python
# app/routes/game.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/game")
async def game():
    return {"message": "Game route"}
```

2. Import in `main.py`:
```python
from app.routes import auth, dashboard, game

app.include_router(game.router)
```

### Add a New Service

1. Create new file in `app/services/`:
```python
# app/services/game_service.py
class GameService:
    @staticmethod
    def get_game_state():
        pass
```

2. Import and use in routes:
```python
from app.services.game_service import GameService
```

### Add a New Model

1. Add to `app/models.py`:
```python
class GameState(Base):
    __tablename__ = "game_states"
    # ... fields
```

2. Run to create table:
```python
from app.database import engine, Base
Base.metadata.create_all(bind=engine)
```

## API Endpoints

### Authentication
- `GET /` - Landing page (redirects if logged in)
- `POST /register` - User registration
- `POST /login` - User authentication
- `GET /logout` - Logout and clear session

### Dashboard
- `GET /dashboard` - Protected dashboard (requires auth)

## Troubleshooting

### Import Errors

If you get import errors:
```bash
# Make sure you're in the root directory
pwd  # Should show .../HackOuluCriM2025

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### Module Not Found

Ensure all `__init__.py` files exist:
```bash
touch app/__init__.py
touch app/routes/__init__.py
touch app/services/__init__.py
```

### Database Connection

Check your `.env` file and database status:
```bash
# PostgreSQL
sudo systemctl status postgresql

# MySQL
sudo systemctl status mysql
```

## Production Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Environment Variables
Set in production:
```bash
export DATABASE_URL=postgresql://...
export SECRET_KEY=...
```

### Docker Support

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```
