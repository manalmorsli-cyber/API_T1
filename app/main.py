from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Task Management API",
    description="Production-grade RESTful CRUD API built for FlyRank Backend AI Engineering Track.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, description="Title cannot be empty.")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, description="New title.")
    done: Optional[bool] = Field(None, description="Status")

class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool

tasks_db: List[dict] = [
    {"id": 1, "title": "Installe Python env", "done": True},
    {"id": 2, "title": "Explore Swagger documentation in /docs", "done": True},
    {"id": 3, "title": "put API_T1 in GitHub", "done": False},
]
id_counter: int = 3

@app.get("/", status_code=status.HTTP_200_OK, tags=["System"])
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks", "/health", "/stats", "/docs"]
    }

@app.get("/health", status_code=status.HTTP_200_OK, tags=["System"])
def health_check():
    return {"status": "ok"}

@app.get("/tasks", response_model=List[TaskResponse], status_code=status.HTTP_200_OK, tags=["Tasks"])
def get_tasks(
    done: Optional[bool] = Query(None, description="Filter status (true/false)"),
    search: Optional[str] = Query(None, description="Search by word the title")
):
    results = tasks_db
    if done is not None:
        results = [t for t in results if t["done"] == done]
    if search:
        results = [t for t in results if search.lower() in t["title"].lower()]
    return results

@app.get("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK, tags=["Tasks"])
def get_single_task(task_id: int):
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )


@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(payload: TaskCreate):
    global id_counter
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title cannot be empty or contain only whitespace"
        )
    
    id_counter += 1
    new_task = {
        "id": id_counter,
        "title": clean_title,
        "done": False
    }
    tasks_db.append(new_task)
    return new_task


@app.put("/tasks/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK, tags=["Tasks"])
def update_task(task_id: int, payload: TaskUpdate):
    for task in tasks_db:
        if task["id"] == task_id:
            if payload.title is not None:
                clean_title = payload.title.strip()
                if not clean_title:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Title cannot be empty"
                    )
                task["title"] = clean_title
            if payload.done is not None:
                task["done"] = payload.done
            return task
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(task_id: int):
    global tasks_db
    for index, task in enumerate(tasks_db):
        if task["id"] == task_id:
            tasks_db.pop(index)
            return None
            
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Task {task_id} not found"
    )

# other stats

@app.get("/stats", status_code=status.HTTP_200_OK, tags=["System"])
def get_stats():
    total = len(tasks_db)
    completed = sum(1 for t in tasks_db if t["done"])
    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": total - completed
    }