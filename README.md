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

---

## Week 3 — Assignment A2: SQLite Persistence

### Why SQLite?
- **Zero-configuration & serverless:** SQLite runs directly inside the Python process using the built-in `sqlite3` module, requiring no separate database server.
- **Single-file portability:** The entire database lives inside `tasks.db`, making local development, testing, and cloning effortless.
- **True persistence:** Unlike Assignment 1's in-memory list, data is written to disk and survives server restarts.

### Database Storage & Setup
- **File location:** `./tasks.db` (created automatically on first startup and ignored via `.gitignore` so every clone starts fresh).
- **Schema:** Table `tasks` with columns `id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `title` (`TEXT NOT NULL`), and `done` (`INTEGER NOT NULL DEFAULT 0`).
- **One-command start:** `uvicorn app.main:app --reload --port 8000`

### Stage 4 — Manual SQL Exploration
Example query executed in SQLite Viewer:
```sql
SELECT COUNT(*) FROM tasks WHERE done = 1;
```
**Result:** Returned `4`, matching the exact count of completed tasks stored in `tasks.db` and exposed by `GET /stats`.

### Database Viewer Screenshot
![SQLite Database Screenshot](./db_screenshot.png)

### Stage 6 — AI vs Me Rematch (SQLite Migration)

#### Prompt Used:
> "Migrate my FastAPI in-memory CRUD task API to Python's built-in sqlite3 using a file named tasks.db. Create a tasks table (id integer primary key, title text, done boolean/integer) if missing, seed 3 tasks only if the table is empty, and keep all 5 CRUD endpoints with 400/404 handling and parameterized ? queries."

#### Concrete Differences Identified:
1. **Row Serialization:** Setting `conn.row_factory = sqlite3.Row` and explicitly converting `0/1` integers back to Python `bool` preserved the exact A1 JSON response contract.
2. **Idempotent Seeding:** Checking `SELECT COUNT(*) FROM tasks` before inserting prevents the 3 sample tasks from duplicating on every server restart.
3. **SQL Injection Safety:** Using parameterized placeholders (`?`) for `LIKE` search queries (`f"%{search}%"`) safely prevents malformed inputs from breaking SQL syntax.