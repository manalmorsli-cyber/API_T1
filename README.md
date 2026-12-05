# FlyRank Backend AI Engineering — Task Management API (BE-01, BE-02 & BE-04)

A production-ready RESTful Task Management API built with **Python 3.11** and **FastAPI**, evolving across three storage layers in the same repository: in-memory list (`BE-01`), SQLite (`BE-02`), and containerized PostgreSQL (`BE-04`).

---

## Features
- Complete CRUD operations (`POST`, `GET`, `PUT`, `DELETE`).
- Explicit HTTP status codes (`200 OK`, `201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found`).
- Data validation powered by Pydantic and SQL injection protection via parameterized queries (`%s`).
- Clean Repository pattern (`app/repository.py`) decoupling database operations from API routes (`app/main.py`).
- Interactive OpenAPI / Swagger UI documentation at `/docs`.
- Filtering (`?done=true`), case-insensitive search (`?search=term`), health check (`/health`), and task metrics (`/stats`).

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

## Assignment BE-04 (A3) — Containerized PostgreSQL Stack

### Architecture & Storage Swap
- **Database:** PostgreSQL 16 running in Docker with a named volume (`taskdata`) so data survives container restarts.
- **Unchanged Routes:** Swapping from SQLite to PostgreSQL required modifying only the storage layer (`app/repository.py`), proving that persistence is an implementation detail behind the API.
- **Secrets Management:** Database credentials are loaded via `.env` (git-ignored), with `.env.example` committed as a safe template.

### Quickstart (One-Command Stack)
```bash
cp .env.example .env
# Update the password in .env to match compose.yaml (dev)
docker compose up --build -d
```

### Verification (`curl -i` & Persistence Proof)
```bash
curl -i http://localhost:8000/tasks
# HTTP/1.1 200 OK
```
Persistence was verified by creating a task via `POST /tasks`, running `docker compose down` followed by `docker compose up -d`, and confirming all rows remained intact in PostgreSQL.

### PostgreSQL Database Screenshot
![PostgreSQL Container Screenshot](./pg_screenshot.png)

### Stage 6 — AI vs Me Rematch (Docker & Postgres)

#### Prompt Used:
> "Containerize my FastAPI task CRUD API with PostgreSQL using psycopg and Docker Compose. Keep routes unchanged by isolating SQL in a repository module, load DATABASE_URL from .env, seed 3 tasks only when empty, and persist Postgres data using a named volume."

#### Concrete Differences Identified:
1. **Service Startup Ordering:** Adding a `pg_isready` healthcheck with `condition: service_healthy` prevented the FastAPI container from crashing while Postgres initialized, whereas a basic `depends_on` starts the API too early.
2. **Internal Docker Networking:** Inside `compose.yaml`, the API connects to host `db` (the Compose service name) rather than `localhost`.
3. **Secret Hygiene:** Keeping `.env` git-ignored while committing `.env.example` prevents leaking database passwords in Git history.

---

## Assignment BE-02 (A2) — SQLite Persistence

### Why SQLite?
- **Zero-configuration & serverless:** Runs directly inside Python using the built-in `sqlite3` module with no external database server required.
- **Single-file portability:** Data persisted locally in `tasks.db` across server restarts.

### Manual SQL Exploration & Viewer Screenshot
```sql
SELECT COUNT(*) FROM tasks WHERE done = 1;
```
![SQLite Database Screenshot](./db_screenshot.png)