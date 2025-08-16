from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.billing import Subscription, Payment
from app.schemas.common import PaginationParams, PaginatedResponse

router = APIRouter()


@router.get("/subscriptions", response_model=PaginatedResponse[dict])
def get_subscriptions(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve subscriptions with pagination.
    """
    subscriptions = db.query(Subscription).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Subscription).count()
    
    subscription_list = [
        {
            "id": sub.id,
            "plan": sub.plan.value,
            "status": sub.status.value,
            "monthly_price": float(sub.monthly_price),
            "currency": sub.currency,
            "billing_cycle": sub.billing_cycle,
            "created_at": sub.created_at
        }
        for sub in subscriptions
    ]
    
    return PaginatedResponse(
        items=subscription_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )


@router.get("/payments", response_model=PaginatedResponse[dict])
def get_payments(
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve payments with pagination.
    """
    payments = db.query(Payment).offset((pagination.page - 1) * pagination.size).limit(pagination.size).all()
    total = db.query(Payment).count()
    
    payment_list = [
        {
            "id": payment.id,
            "amount": float(payment.amount),
            "currency": payment.currency,
            "status": payment.status.value,
            "payment_method": payment.payment_method.value if payment.payment_method else None,
            "created_at": payment.created_at
        }
        for payment in payments
    ]
    
    return PaginatedResponse(
        items=payment_list,
        total=total,
        page=pagination.page,
        size=pagination.size,
        pages=(total + pagination.size - 1) // pagination.size
    )
