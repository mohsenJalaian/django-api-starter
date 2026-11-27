# Django API Starter

A clean, extensible, and production-oriented REST API starter built with **Django** and **Django REST Framework**.

This project provides a foundation for building secure REST APIs, featuring JWT authentication, task and category management, filtering, search, pagination, API documentation, and environment-based settings.

## Features

- **JWT Authentication** – Secure authentication using access and refresh tokens.
- **Task Management** – Create, retrieve, update, and delete tasks.
- **Category Management** – Organize tasks into categories.
- **User Data Isolation** – Users can access and manage their own resources.
- **Filtering, Search, and Ordering** – Query API resources efficiently.
- **Pagination** – Paginated API responses.
- **API Documentation** – Interactive Swagger UI and ReDoc documentation.
- **Custom Exception Handling** – Consistent API error responses.
- **Request Throttling** – Configurable anonymous and authenticated-user rate limits.
- **Environment-based Configuration** – Separate development and production settings.
- **Code Quality** – Ruff linting and automated tests.

## Tech Stack

- Python 3.14+
- Django 5.2
- Django REST Framework
- Simple JWT
- django-filter
- drf-spectacular
- SQLite (development)
- PostgreSQL (production)
- Redis (production cache)
- Ruff

## Project Structure

```text
django-api-starter/
├── categories/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── tests.py
├── tasks/
│   ├── migrations/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── tests.py
├── config/
│   └── settings/
│       ├── __init__.py
│       ├── base.py
│       ├── development.py
│       └── production.py
├── .env.example
├── manage.py
├── requirements.txt
└── pyproject.toml
```

## Getting Started

### Prerequisites

- Python 3.14 or later
- Git
- PostgreSQL and Redis for production deployment

### 1. Clone the repository

```bash
git clone https://github.com/mohsenJalaian/django-api-starter.git
cd django-api-starter
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local environment