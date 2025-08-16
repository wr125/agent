from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, JSON, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class TaskPriority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    
    # Task details
    title = Column(String(255), nullable=False)
    description = Column(Text)
    task_type = Column(String(100))  # "content_creation", "data_analysis", etc.
    
    # Input data
    input_data = Column(JSON)  # Task input parameters
    input_files = Column(JSON)  # List of input file references
    
    # Configuration
    priority = Column(Enum(TaskPriority), default=TaskPriority.NORMAL, nullable=False)
    timeout_minutes = Column(Integer, default=60)
    retry_count = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    
    # Status and tracking
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    assigned_at = Column(DateTime(timezone=True))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Execution details
    execution_id = Column(String(255))  # External execution ID
    workflow_execution_id = Column(Integer, ForeignKey("workflow_executions.id"))
    workflow_step_execution_id = Column(Integer, ForeignKey("workflow_step_executions.id"))
    
    # Cost tracking
    estimated_cost = Column(Float)
    actual_cost = Column(Float)
    cost_currency = Column(String(3), default="USD")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="tasks")
    agent = relationship("Agent", back_populates="tasks")
    result = relationship("TaskResult", back_populates="task", uselist=False)
    
    def __repr__(self):
        return f"<Task(id={self.id}, title='{self.title}', status='{self.status}')>"
    
    @property
    def duration_seconds(self) -> float:
        """Calculate task duration in seconds."""
        if not self.started_at or not self.completed_at:
            return 0.0
        return (self.completed_at - self.started_at).total_seconds()
    
    @property
    def is_complete(self) -> bool:
        """Check if task is complete (success or failure)."""
        return self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED, TaskStatus.TIMEOUT]
    
    @property
    def can_retry(self) -> bool:
        """Check if task can be retried."""
        return (
            self.status in [TaskStatus.FAILED, TaskStatus.TIMEOUT] and
            self.retry_count < self.max_retries
        )


class TaskResult(Base):
    __tablename__ = "task_results"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, unique=True)
    
    # Result data
    output_data = Column(JSON)  # Main output data
    output_files = Column(JSON)  # List of output file references
    task_metadata = Column(JSON)  # Additional metadata
    
    # Quality metrics
    confidence_score = Column(Float)  # 0.0 to 1.0
    quality_score = Column(Float)  # 0.0 to 1.0
    relevance_score = Column(Float)  # 0.0 to 1.0
    
    # Execution metrics
    tokens_used = Column(Integer)
    processing_time_seconds = Column(Float)
    memory_usage_mb = Column(Float)
    
    # Error information
    error_message = Column(Text)
    error_code = Column(String(100))
    error_details = Column(JSON)
    
    # User feedback
    user_rating = Column(Integer)  # 1-5 stars
    user_feedback = Column(Text)
    user_feedback_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    task = relationship("Task", back_populates="result")
    
    def __repr__(self):
        return f"<TaskResult(task_id={self.task_id})>"
    
    @property
    def overall_score(self) -> float:
        """Calculate overall quality score."""
        scores = []
        if self.confidence_score is not None:
            scores.append(self.confidence_score)
        if self.quality_score is not None:
            scores.append(self.quality_score)
        if self.relevance_score is not None:
            scores.append(self.relevance_score)
        
        if not scores:
            return 0.0
        
        return sum(scores) / len(scores)
    
    @property
    def has_error(self) -> bool:
        """Check if result contains an error."""
        return bool(self.error_message or self.error_code)
