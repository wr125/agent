from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, JSON, ForeignKey, Float, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base


class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    CANCELLED = "cancelled"
    PAST_DUE = "past_due"
    TRIAL = "trial"
    EXPIRED = "expired"


class SubscriptionPlan(str, enum.Enum):
    FREE = "free"
    STARTER = "starter"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"
    CUSTOM = "custom"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentMethod(str, enum.Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    BANK_TRANSFER = "bank_transfer"
    PAYPAL = "paypal"
    STRIPE = "stripe"


class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Subscription details
    plan = Column(Enum(SubscriptionPlan), nullable=False)
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.INACTIVE, nullable=False)
    
    # Billing information
    monthly_price = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    billing_cycle = Column(String(20), default="monthly")  # "monthly", "yearly", "custom"
    
    # Limits and features
    max_agents = Column(Integer, default=1)
    max_workflows = Column(Integer, default=5)
    max_tasks_per_month = Column(Integer, default=100)
    max_storage_gb = Column(Integer, default=1)
    
    # Trial information
    trial_start = Column(DateTime(timezone=True))
    trial_end = Column(DateTime(timezone=True))
    trial_days = Column(Integer, default=0)
    
    # Billing dates
    current_period_start = Column(DateTime(timezone=True))
    current_period_end = Column(DateTime(timezone=True))
    cancel_at_period_end = Column(Boolean, default=False)
    cancelled_at = Column(DateTime(timezone=True))
    
    # External references
    stripe_subscription_id = Column(String(255))
    stripe_customer_id = Column(String(255))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="subscriptions")
    usage_records = relationship("UsageRecord", back_populates="subscription")
    
    def __repr__(self):
        return f"<Subscription(id={self.id}, plan='{self.plan}', status='{self.status}')>"
    
    @property
    def is_trial(self) -> bool:
        """Check if subscription is in trial period."""
        if not self.trial_end:
            return False
        from datetime import datetime
        return datetime.utcnow() < self.trial_end
    
    @property
    def days_until_renewal(self) -> int:
        """Calculate days until next renewal."""
        if not self.current_period_end:
            return 0
        from datetime import datetime
        delta = self.current_period_end - datetime.utcnow()
        return max(0, delta.days)


class UsageRecord(Base):
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"), nullable=False)
    
    # Usage details
    usage_type = Column(String(100), nullable=False)  # "tasks", "storage", "api_calls"
    quantity = Column(Float, nullable=False)  # Amount used
    unit = Column(String(50))  # "tasks", "gb", "calls"
    
    # Billing
    unit_price = Column(Numeric(10, 4), nullable=False)
    total_cost = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD")
    
    # Period
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    
    # Metadata
    description = Column(Text)
    payment_metadata = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    subscription = relationship("Subscription", back_populates="usage_records")
    
    def __repr__(self):
        return f"<UsageRecord(id={self.id}, type='{self.usage_type}', quantity={self.quantity})>"


class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Payment details
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=False)
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Payment method
    payment_method = Column(Enum(PaymentMethod))
    payment_method_id = Column(String(255))
    
    # Billing information
    description = Column(Text)
    invoice_number = Column(String(255))
    receipt_url = Column(String(500))
    
    # External references
    stripe_payment_intent_id = Column(String(255))
    stripe_charge_id = Column(String(255))
    
    # Error information
    error_message = Column(Text)
    error_code = Column(String(100))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    processed_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="payments")
    
    def __repr__(self):
        return f"<Payment(id={self.id}, amount={self.amount}, status='{self.status}')>"
    
    @property
    def is_successful(self) -> bool:
        """Check if payment was successful."""
        return self.status == PaymentStatus.COMPLETED
    
    @property
    def is_refundable(self) -> bool:
        """Check if payment can be refunded."""
        return self.status == PaymentStatus.COMPLETED and self.processed_at is not None
