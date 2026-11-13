# FlyRank Backend AI Engineering — Assignment BE-01: API_T1

A clean, production-ready RESTful Task Management API built with **Python 3.10+** and **FastAPI**.

## Features
- Complete CRUD operations (`POST`, `GET`, `PUT`, `DELETE`).
- Explicit HTTP status codes (`200 OK`, `201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found`).
- Data validation powered by Pydantic.
- Interactive OpenAPI / Swagger UI documentation generated at `/docs`.
- Query parameters support for filtering (`?done=true`) and searching (`?search=term`).
- System health check (`/health`) and metrics endpoint (`/stats`).

---

## API Endpoints Reference

| Method | Endpoint | Description | Expected Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | API Metadata | `200 OK` |
| `GET` | `/health` | Server Health Status | `200 OK` |
| `GET` | `/tasks` | List all tasks (supports `?done=` & `?search=`) | `200 OK` |
| `GET` | `/tasks/{id}` | Retrieve single task | `200 OK` / `404 Not Found` |
| `POST` | `/tasks` | Create a new task | `201 Created` / `400 Bad Request` |
| `PUT` | `/tasks/{id}` | Update existing task | `200 OK` / `400` / `404` |
| `DELETE` | `/tasks/{id}` | Delete a task | `204 No Content` / `404` |
| `GET` | `/stats` | Task statistics overview | `200 OK` |

---

## Quickstart Guide

### 1. Installation
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt