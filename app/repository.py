import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:dev@db:5432/tasks")

def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)
            cur.execute("SELECT COUNT(*) AS count FROM tasks")
            if cur.fetchone()["count"] == 0:
                seed_tasks = [
                    ("Containerize FastAPI application with Docker", True),
                    ("Connect API to PostgreSQL via psycopg", True),
                    ("Verify volume persistence across restarts", False),
                ]
                cur.executemany(
                    "INSERT INTO tasks (title, done) VALUES (%s, %s)",
                    seed_tasks
                )
        conn.commit()

def fetch_tasks(done=None, search=None):
    query = "SELECT id, title, done FROM tasks WHERE 1=1"
    params = []
    if done is not None:
        query += " AND done = %s"
        params.append(done)
    if search:
        query += " AND title ILIKE %s"
        params.append(f"%{search}%")
    query += " ORDER BY id ASC"
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()

def fetch_task_by_id(task_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, done FROM tasks WHERE id = %s", (task_id,))
            return cur.fetchone()

def insert_task(title: str):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id, title, done",
                (title, False)
            )
            new_task = cur.fetchone()
        conn.commit()
        return new_task

def update_task_by_id(task_id: int, title=None, done=None):
    existing = fetch_task_by_id(task_id)
    if not existing:
        return None
    new_title = title if title is not None else existing["title"]
    new_done = done if done is not None else existing["done"]
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING id, title, done",
                (new_title, new_done, task_id)
            )
            updated = cur.fetchone()
        conn.commit()
        return updated

def delete_task_by_id(task_id: int) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,))
            deleted = cur.fetchone()
        conn.commit()
        return deleted is not None

def fetch_stats():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM tasks")
            total = cur.fetchone()["total"]
            cur.execute("SELECT COUNT(*) AS completed FROM tasks WHERE done = TRUE")
            completed = cur.fetchone()["completed"]
            return {
                "total_tasks": total,
                "completed_tasks": completed,
                "pending_tasks": total - completed
            }