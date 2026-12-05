from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from app import repository

@asynccontextmanager
async def lifespan(app: FastAPI):
    repository.init_db()
    yield

app = FastAPI(
    title="Task Management API (Containerized PostgreSQL)",
    description="Production RESTful CRUD API backed by PostgreSQL & Docker — FlyRank W3·A3.",
    version="3.0.0",
    lifespan=lifespan
)

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    done: Optional[bool] = None

class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool

@app.get("/", status_code=status.HTTP_200_OK, tags=["System"])
def read_root():
    return {
        "name": "Task API",
        "version": "3.0 (PostgreSQL + Docker)",
        "endpoints": ["/tasks", "/health", "/stats", "/docs"]
    }

@app.get("/health", status_code=status.HTTP_200_OK, tags=["System"])
def health_check():
    return {"status": "ok", "database": "postgresql"}

@app.get("/tasks", response_model=List[TaskResponse], status_code=status.HTTP_200_OK, tags=["Tasks"])
def get_tasks(
    done: Optional[bool] = Query(None),
    search: Optional[str] = Query(None)
):
    return repository.fetch_tasks(done=done, search=search)

@app.get("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK, tags=["Tasks"])
def get_single_task(task_id: int):
    task = repository.fetch_task_by_id(task_id)
    if not task:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"error": "Task not found"})
    return task

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(payload: TaskCreate):
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Title cannot be empty")
    return repository.insert_task(clean_title)

@app.put("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK, tags=["Tasks"])
def update_task(task_id: int, payload: TaskUpdate):
    clean_title = None
    if payload.title is not None:
        clean_title = payload.title.strip()
        if not clean_title:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Title cannot be empty")
    updated = repository.update_task_by_id(task_id, title=clean_title, done=payload.done)
    if not updated:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"error": "Task not found"})
    return updated

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(task_id: int):
    if not repository.delete_task_by_id(task_id):
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"error": "Task not found"})
    return None

@app.get("/stats", status_code=status.HTTP_200_OK, tags=["System"])
def get_stats():
    return repository.fetch_stats()