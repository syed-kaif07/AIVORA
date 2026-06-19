# Aivora API

Aivora API is a robust backend application built with **FastAPI**, **SQLAlchemy**, and **Alembic**. It features multi-tenant hospital/clinic isolation, Role-Based Access Control (RBAC), and a comprehensive patient consent tracking and audit log system.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- PostgreSQL database

### 1. Installation
Clone the repository, navigate to the project directory, and create a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (Command Prompt):
.\venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the root directory (based on the configuration below):

```ini
DATABASE_URL="postgresql://user:password@host:port/dbname"
DIRECT_URL="postgresql://user:password@host:port/dbname" # Used for direct migrations
JWT_SECRET="your-super-secret-key"
JWT_ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### 3. Database Migrations
Apply Alembic migrations to set up the database tables:

```bash
alembic upgrade head
```

### 4. Seed the Database
Seed the initial hospital, admin/chief physician accounts, and mock patients for testing:

```bash
# Seed the initial Chief Physician admin and Aivora General Hospital
python scripts/seed_admin.py

# Seed mock patient records
python scripts/seed_patient.py
```

### 5. Running the Application
Start the FastAPI development server with uvicorn:

```bash
uvicorn app.main:app --reload
```
Once started, the API is accessible at:
* **Interactive API Docs (Swagger UI):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc Docs:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
* **Base Endpoint:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 📁 Project Structure

```text
├── alembic/              # Database migration scripts & configuration
├── app/                  # Main application source code
│   ├── api/              # API router endpoints (Auth, Users, Consent)
│   ├── core/             # Core settings, security, and dependencies
│   ├── db/               # Database connection and session setup
│   ├── models/           # SQLAlchemy Declarative Models (User, Hospital, Patient, etc.)
│   ├── schemas/          # Pydantic schemas for request/response validation
│   └── main.py           # FastAPI application entry point
├── scripts/              # Seeding and debugging scripts
├── alembic.ini           # Alembic configuration file
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

## 🔑 Core Features & API Endpoints

### 1. Authentication & RBAC (`/auth`)
Secured by JWT tokens with refresh token support.
- `POST /auth/login` - Login with credentials and receive access + refresh tokens.
- `POST /auth/refresh` - Obtain a new access token using a refresh token.
- `GET /auth/me` - Retrieve the current authenticated user's profile.

### 2. User Management (`/users`)
- `POST /users/` - Creates new users (e.g., Doctors, Admins) scoped to the creator's hospital ID. Restrictive access to `admin` and `chief_physician` roles.

### 3. Consent Tracking Subsystem (`/consent`)
Handles capturing and recording of patient consent for audit logging.
- `POST /consent/request` - Initiate a consent request.
- `POST /consent/record` - Record patient consent response. Features automatic user-hospital scoping, upserting consent records, and generating next workflow steps.

---

## 🧪 Testing and Verification
The workspace includes test files to verify database connectivity and authorization:
- `test.py` - Verifies connections to the configured PostgreSQL database.
- `test_auth.py` - Runs checks on JWT signing, verification, and role-based permissions.
