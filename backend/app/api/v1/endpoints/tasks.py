from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.task import Task
from app.schemas.common import PaginationParams, PaginatedResponse

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[dict])
def get_tasks(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve tasks with pagination.
    """
    tasks = db.query(Task).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Task).count()
    
    task_list = [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status.value,
            "priority": task.priority.value,
            "task_type": task.task_type,
            "created_at": task.created_at
        }
        for task in tasks
    ]
    
    return PaginatedResponse(
        items=task_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )


@router.get("/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)) -> Any:
    """
    Get task by ID.
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status.value,
        "priority": task.priority.value,
        "task_type": task.task_type,
        "input_data": task.input_data,
        "created_at": task.created_at,
        "started_at": task.started_at,
        "completed_at": task.completed_at
    }
