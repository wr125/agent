from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.workflow import Workflow
from app.schemas.common import PaginationParams, PaginatedResponse

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[dict])
def get_workflows(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve workflows with pagination.
    """
    workflows = db.query(Workflow).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Workflow).count()
    
    workflow_list = [
        {
            "id": workflow.id,
            "name": workflow.name,
            "description": workflow.description,
            "status": workflow.status.value,
            "version": workflow.version,
            "is_template": workflow.is_template,
            "is_public": workflow.is_public
        }
        for workflow in workflows
    ]
    
    return PaginatedResponse(
        items=workflow_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )


@router.get("/{workflow_id}")
def get_workflow(workflow_id: int, db: Session = Depends(get_db)) -> Any:
    """
    Get workflow by ID.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    return {
        "id": workflow.id,
        "name": workflow.name,
        "description": workflow.description,
        "status": workflow.status.value,
        "version": workflow.version,
        "is_template": workflow.is_template,
        "is_public": workflow.is_public,
        "config": workflow.config,
        "triggers": workflow.triggers
    }
