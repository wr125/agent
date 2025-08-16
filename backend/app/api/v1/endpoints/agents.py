from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.agent import Agent
from app.schemas.common import PaginationParams, PaginatedResponse

router = APIRouter()


@router.get("/", response_model=PaginatedResponse[dict])
def get_agents(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve available agents with pagination.
    """
    agents = db.query(Agent).filter(Agent.is_public == True).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Agent).filter(Agent.is_public == True).count()
    
    # Convert to dict for now - you'd want proper schemas here
    agent_list = [
        {
            "id": agent.id,
            "name": agent.name,
            "description": agent.description,
            "category": agent.category.value,
            "pricing_model": agent.pricing_model.value,
            "base_price": agent.base_price,
            "average_rating": agent.average_rating,
            "total_ratings": agent.total_ratings
        }
        for agent in agents
    ]
    
    return PaginatedResponse(
        items=agent_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )


@router.get("/{agent_id}")
def get_agent(agent_id: int, db: Session = Depends(get_db)) -> Any:
    """
    Get agent by ID.
    """
    agent = db.query(Agent).filter(Agent.id == agent_id, Agent.is_public == True).first()
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    return {
        "id": agent.id,
        "name": agent.name,
        "description": agent.description,
        "category": agent.category.value,
        "pricing_model": agent.pricing_model.value,
        "base_price": agent.base_price,
        "average_rating": agent.average_rating,
        "total_ratings": agent.total_ratings,
        "capabilities": agent.capabilities,
        "skills": agent.skills
    }
