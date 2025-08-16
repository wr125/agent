from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base


class AgentStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    SUSPENDED = "suspended"


class AgentCategory(str, enum.Enum):
    CONTENT_CREATION = "content_creation"
    DATA_ANALYSIS = "data_analysis"
    CUSTOMER_SERVICE = "customer_service"
    SALES_MARKETING = "sales_marketing"
    RESEARCH = "research"
    AUTOMATION = "automation"
    CREATIVE = "creative"
    TECHNICAL = "technical"


class PricingModel(str, enum.Enum):
    PER_TASK = "per_task"
    PER_HOUR = "per_hour"
    SUBSCRIPTION = "subscription"
    USAGE_BASED = "usage_based"


class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    short_description = Column(String(500))
    
    # Provider information
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Agent details
    category = Column(Enum(AgentCategory), nullable=False)
    capabilities = Column(JSON)  # List of capabilities
    skills = Column(JSON)  # List of skills
    limitations = Column(JSON)  # List of limitations
    
    # Configuration
    config = Column(JSON)  # Agent-specific configuration
    model_config = Column(JSON)  # AI model configuration
    tools_config = Column(JSON)  # Available tools configuration
    
    # Pricing
    pricing_model = Column(Enum(PricingModel), nullable=False)
    base_price = Column(Float, nullable=False)
    price_per_task = Column(Float)
    price_per_hour = Column(Float)
    subscription_price = Column(Float)
    usage_multiplier = Column(Float, default=1.0)
    
    # Status and availability
    status = Column(Enum(AgentStatus), default=AgentStatus.ACTIVE, nullable=False)
    is_public = Column(Boolean, default=True)
    max_concurrent_tasks = Column(Integer, default=10)
    current_task_count = Column(Integer, default=0)
    
    # Performance metrics
    total_tasks_completed = Column(Integer, default=0)
    average_rating = Column(Float, default=0.0)
    total_ratings = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_active = Column(DateTime(timezone=True))
    
    # Relationships
    provider = relationship("User", back_populates="agents")
    profile = relationship("AgentProfile", back_populates="agent", uselist=False)
    ratings = relationship("AgentRating", back_populates="agent")
    tasks = relationship("Task", back_populates="agent")
    
    def __repr__(self):
        return f"<Agent(id={self.id}, name='{self.name}', category='{self.category}')>"
    
    @property
    def is_available(self) -> bool:
        """Check if the agent is available for new tasks."""
        return (
            self.status == AgentStatus.ACTIVE and
            self.current_task_count < self.max_concurrent_tasks
        )
    
    @property
    def price_info(self) -> dict:
        """Get pricing information based on the pricing model."""
        if self.pricing_model == PricingModel.PER_TASK:
            return {"model": "per_task", "price": self.price_per_task}
        elif self.pricing_model == PricingModel.PER_HOUR:
            return {"model": "per_hour", "price": self.price_per_hour}
        elif self.pricing_model == PricingModel.SUBSCRIPTION:
            return {"model": "subscription", "price": self.subscription_price}
        elif self.pricing_model == PricingModel.USAGE_BASED:
            return {"model": "usage_based", "base_price": self.base_price, "multiplier": self.usage_multiplier}
        return {"model": "unknown", "price": self.base_price}


class AgentProfile(Base):
    __tablename__ = "agent_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, unique=True)
    
    # Detailed information
    long_description = Column(Text)
    use_cases = Column(JSON)  # List of use cases
    sample_outputs = Column(JSON)  # Sample outputs/examples
    requirements = Column(JSON)  # Input requirements
    output_format = Column(JSON)  # Output format specification
    
    # Media
    logo_url = Column(String(500))
    banner_url = Column(String(500))
    demo_video_url = Column(String(500))
    
    # Documentation
    documentation_url = Column(String(500))
    api_docs_url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    agent = relationship("Agent", back_populates="profile")
    
    def __repr__(self):
        return f"<AgentProfile(agent_id={self.agent_id})>"


class AgentRating(Base):
    __tablename__ = "agent_ratings"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Rating details
    overall_rating = Column(Float, nullable=False)  # 1-5 stars
    quality_rating = Column(Float)  # 1-5 stars
    speed_rating = Column(Float)  # 1-5 stars
    value_rating = Column(Float)  # 1-5 stars
    
    # Review
    review_text = Column(Text)
    pros = Column(JSON)  # List of pros
    cons = Column(JSON)  # List of cons
    
    # Metadata
    task_id = Column(Integer, ForeignKey("tasks.id"))  # Optional: rating for specific task
    is_verified_user = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    agent = relationship("Agent", back_populates="ratings")
    user = relationship("User", back_populates="agent_ratings")
    
    def __repr__(self):
        return f"<AgentRating(agent_id={self.agent_id}, user_id={self.user_id}, rating={self.overall_rating})>"

