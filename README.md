# Mini Domain Controller

Mini Domain Controller is a professional portfolio backend project that simulates a lightweight company domain controller. It is not a Windows Active Directory implementation. It demonstrates authentication, role-based access control, user and group management, device inventory, account lockout logic, security policy management, and audit logging through a clean FastAPI API.

## Features

- JWT bearer authentication with hashed passwords
- Automatic first-user admin promotion
- Admin and user roles with protected endpoints
- User, group, device, policy, and audit log APIs
- Login attempt tracking and account lockout after five failed attempts
- Audit logs for security-relevant actions
- PostgreSQL runtime database with SQLAlchemy models
- Docker Compose setup for API and PostgreSQL
- Pytest coverage for health, registration, login, failed attempts, and lockout

## Tech Stack

- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- JWT authentication with `python-jose`
- `passlib[bcrypt]` with `bcrypt==4.0.1`
- Docker Compose
- Pytest
- Uvicorn

## Architecture Overview

The application is organized as a layered FastAPI backend:

- `app/main.py` creates the FastAPI application and registers routers.
- `app/core/` contains configuration, database setup, JWT/password helpers, and RBAC dependencies.
- `app/models/` contains SQLAlchemy database models.
- `app/schemas/` contains Pydantic request and response models.
- `app/api/v1/` contains versioned API route handlers.
- `app/services/` contains reusable authentication and audit logging logic.
- `tests/` contains basic API behavior tests.

## API Endpoints

| Area | Method | Endpoint | Access |
| --- | --- | --- | --- |
| Health | GET | `/health` | Public |
| Auth | POST | `/api/v1/auth/register` | Public |
| Auth | POST | `/api/v1/auth/login` | Public, OAuth2 form data |
| Users | GET | `/api/v1/users` | Admin |
| Users | GET | `/api/v1/users/me` | Authenticated |
| Users | GET | `/api/v1/users/{user_id}` | Admin or own profile |
| Users | POST | `/api/v1/users` | Admin |
| Users | PUT | `/api/v1/users/{user_id}` | Admin |
| Users | DELETE | `/api/v1/users/{user_id}` | Admin |
| Groups | POST | `/api/v1/groups` | Admin |
| Groups | GET | `/api/v1/groups` | Admin |
| Groups | POST | `/api/v1/groups/{group_id}/members/{user_id}` | Admin |
| Groups | DELETE | `/api/v1/groups/{group_id}/members/{user_id}` | Admin |
| Devices | POST | `/api/v1/devices` | Admin |
| Devices | GET | `/api/v1/devices` | Admin or assigned user |
| Devices | GET | `/api/v1/devices/{device_id}` | Admin or assigned user |
| Devices | PUT | `/api/v1/devices/{device_id}` | Admin |
| Devices | DELETE | `/api/v1/devices/{device_id}` | Admin |
| Policies | POST | `/api/v1/policies` | Admin |
| Policies | GET | `/api/v1/policies` | Admin |
| Policies | PUT | `/api/v1/policies/{policy_id}` | Admin |
| Audit Logs | GET | `/api/v1/audit-logs` | Admin |

## Docker Quick Start

1. Copy the environment file:

   ```bash
   cp .env.example .env
   ```

2. Start the API and database:

   ```bash
   docker compose up --build
   ```

3. Open the API:

   - API: `http://localhost:8000`
   - Swagger docs: `http://localhost:8000/docs`

## Local Development

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file from `.env.example` and point `DATABASE_URL` to your PostgreSQL instance.

4. Run the API:

   ```bash
   uvicorn app.main:app --reload
   ```

## Environment Variables

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy database connection string |
| `SECRET_KEY` | Secret used to sign JWT tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT expiration time in minutes |
| `POSTGRES_USER` | PostgreSQL username for Docker Compose |
| `POSTGRES_PASSWORD` | PostgreSQL password for Docker Compose |
| `POSTGRES_DB` | PostgreSQL database name for Docker Compose |

## Testing

Run the test suite:

```bash
pytest
```

The tests use SQLite through the `DATABASE_URL` test environment setting, so they do not require PostgreSQL.

## Example Admin/User Workflow

1. Register the first account with `POST /api/v1/auth/register`. This account becomes an admin automatically.
2. Log in with `POST /api/v1/auth/login` and copy the returned bearer token.
3. Use the admin token to create users, groups, devices, and policies.
4. Assign a device to a normal user through the device `owner_user_id`.
5. Log in as the normal user and call `GET /api/v1/users/me` to view the profile.
6. Call `GET /api/v1/devices` as the normal user to see only assigned devices.
7. Review security activity with `GET /api/v1/audit-logs` as an admin.

## Azure-Ready Deployment Note

This project is containerized with Docker and configured through environment variables, so it is ready to be adapted for Azure container-based hosting. No Azure deployment files are included yet.

## Screenshots

Add Swagger UI screenshots here after running the API locally:

- Swagger overview: `http://localhost:8000/docs`
- Auth endpoints
- User and device management endpoints
- Audit log endpoint
