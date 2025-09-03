# README: SideFX FastAPI Backend with OpenFDA Integration

This project serves as the backend for **SideFX**, a medication tracking and symptom logging app. It includes database models, APIs for users and medications, and integrates with the **OpenFDA Drug Labeling API** to retrieve official medication data.

---

## 🚀 Server Startup Instructions

### 1. Prerequisites

- Python 3.10+
- Docker (for PostgreSQL DB)
- `pip` for package installation

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or manually install:

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary httpx python-dotenv
```

### 3. Start PostgreSQL via Docker

```bash
docker compose up -d
```

Ensure your `.env` file contains:

```
DATABASE_URL=postgresql://postgres:password@db:5432/sidefx
```

### 4. Start the FastAPI Server

```bash
uvicorn app.main:app --reload
```

Server runs at: `http://localhost:8000`

---

## 🌐 APIs Connected

### ✅ OpenFDA Drug Labeling API

- **Base URL:** [https://api.fda.gov/drug/label.json](https://api.fda.gov/drug/label.json)
- **Purpose:** Fetch medication data including side effects, indications, and warnings.
- **Usage Example:**

```
GET /api/external-search?query=ibuprofen
```

---

## 🔧 Libraries Used

| Library             | Purpose                                |
| ------------------- | -------------------------------------- |
| **FastAPI**         | Main web framework for API routing     |
| **SQLAlchemy**      | ORM for database models                |
| **psycopg2-binary** | PostgreSQL driver                      |
| **httpx**           | HTTP client for OpenFDA API requests   |
| **python-dotenv**   | Load environment variables from `.env` |
| **Uvicorn**         | ASGI server for running FastAPI        |

---

## 📌 Coming Features

- Auto-population of medication side effects from OpenFDA when a new medication is added.
- Redis caching for API queries
- Unit tests and CI integration

---

## 🧪 Test Your Setup

Visit `http://localhost:8000/docs` for Swagger UI and try the endpoints directly.

---

Let us know if you want help setting up frontend, CI/CD, deployment or automated OpenFDA ingestion!

