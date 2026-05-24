from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from app.schemas import TaskCreate, Task, TaskStatusUpdate, TaskStatus
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    current_user = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.create(task_data.dict(), current_user.id)
    return task

@router.get("/", response_model=list[Task])
def list_tasks(
    status: Optional[TaskStatus] = None,
    min_priority: Optional[int] = None,
    current_user = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    tasks = storage.get_all_for_user(current_user.id, status, min_priority)
    return tasks

@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.get_by_id(task_id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    update: TaskStatusUpdate,
    current_user = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    task = storage.update_status(task_id, current_user.id, update.status)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    if not storage.delete(task_id, current_user.id):
        raise HTTPException(status_code=404, detail="Task not found")
    return