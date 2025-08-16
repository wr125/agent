from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.integration import Integration
from app.schemas.common import PaginationParams, PaginatedResponse

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[dict])
def get_integrations(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve integrations with pagination.
    """
    integrations = db.query(Integration).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Integration).count()
    
    integration_list = [
        {
            "id": integration.id,
            "name": integration.name,
            "type": integration.type.value,
            "description": integration.description,
            "status": integration.status.value,
            "last_sync": integration.last_sync
        }
        for integration in integrations
    ]
    
    return PaginatedResponse(
        items=integration_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )


@router.get("/{integration_id}")
def get_integration(integration_id: int, db: Session = Depends(get_db)) -> Any:
    """
    Get integration by ID.
    """
    integration = db.query(Integration).filter(Integration.id == integration_id).first()
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    return {
        "id": integration.id,
        "name": integration.name,
        "type": integration.type.value,
        "description": integration.description,
        "status": integration.status.value,
        "config": integration.config,
        "permissions": integration.permissions,
        "scopes": integration.scopes,
        "last_sync": integration.last_sync,
        "error_count": integration.error_count
    }
