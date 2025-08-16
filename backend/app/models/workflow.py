from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, JSON, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base


class WorkflowStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class WorkflowExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class WorkflowStepStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class Workflow(Base):
    __tablename__ = "workflows"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Basic information
    name = Column(String(255), nullable=False)
    description = Column(Text)
    version = Column(String(20), default="1.0.0")
    
    # Configuration
    config = Column(JSON)  # Workflow configuration
    triggers = Column(JSON)  # List of trigger conditions
    schedule = Column(JSON)  # Cron schedule if applicable
    
    # Status and settings
    status = Column(Enum(WorkflowStatus), default=WorkflowStatus.DRAFT, nullable=False)
    is_template = Column(Boolean, default=False)  # Can be used as template
    is_public = Column(Boolean, default=False)  # Available to other users
    
    # Execution settings
    max_concurrent_executions = Column(Integer, default=5)
    timeout_minutes = Column(Integer, default=60)
    retry_count = Column(Integer, default=3)
    retry_delay_minutes = Column(Integer, default=5)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_executed = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="workflows")
    steps = relationship("WorkflowStep", back_populates="workflow", order_by="WorkflowStep.order")
    executions = relationship("WorkflowExecution", back_populates="workflow")
    
    def __repr__(self):
        return f"<Workflow(id={self.id}, name='{self.name}', status='{self.status}')>"
    
    @property
    def is_executable(self) -> bool:
        """Check if the workflow can be executed."""
        return (
            self.status == WorkflowStatus.ACTIVE and
            len(self.steps) > 0
        )


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    
    # Step information
    name = Column(String(255), nullable=False)
    description = Column(Text)
    order = Column(Integer, nullable=False)  # Execution order
    
    # Agent configuration
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    agent_config = Column(JSON)  # Agent-specific configuration
    
    # Input/Output mapping
    input_mapping = Column(JSON)  # How to map inputs from previous steps
    output_mapping = Column(JSON)  # How to map outputs to next steps
    
    # Execution control
    is_required = Column(Boolean, default=True)
    timeout_minutes = Column(Integer)
    retry_count = Column(Integer, default=0)
    
    # Conditional execution
    condition = Column(JSON)  # Condition for step execution
    on_failure = Column(String(50), default="fail")  # "fail", "skip", "retry"
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    workflow = relationship("Workflow", back_populates="steps")
    agent = relationship("Agent")
    
    def __repr__(self):
        return f"<WorkflowStep(id={self.id}, name='{self.name}', order={self.order})>"


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Execution details
    execution_id = Column(String(255), unique=True, index=True)  # External execution ID
    status = Column(Enum(WorkflowExecutionStatus), default=WorkflowExecutionStatus.PENDING, nullable=False)
    
    # Input/Output
    input_data = Column(JSON)  # Input data for the workflow
    output_data = Column(JSON)  # Final output data
    execution_metadata = Column(JSON)  # Execution metadata
    
    # Execution tracking
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Float)
    
    # Error handling
    error_message = Column(Text)
    error_details = Column(JSON)
    
    # Performance metrics
    total_steps = Column(Integer, default=0)
    completed_steps = Column(Integer, default=0)
    failed_steps = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    workflow = relationship("Workflow", back_populates="executions")
    user = relationship("User")
    step_executions = relationship("WorkflowStepExecution", back_populates="workflow_execution")
    
    def __repr__(self):
        return f"<WorkflowExecution(id={self.id}, workflow_id={self.workflow_id}, status='{self.status}')>"
    
    @property
    def progress_percentage(self) -> float:
        """Calculate execution progress as percentage."""
        if self.total_steps == 0:
            return 0.0
        return (self.completed_steps / self.total_steps) * 100
    
    @property
    def is_complete(self) -> bool:
        """Check if execution is complete (success or failure)."""
        return self.status in [WorkflowExecutionStatus.COMPLETED, WorkflowExecutionStatus.FAILED, WorkflowExecutionStatus.CANCELLED]


class WorkflowStepExecution(Base):
    __tablename__ = "workflow_step_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_execution_id = Column(Integer, ForeignKey("workflow_executions.id"), nullable=False)
    workflow_step_id = Column(Integer, ForeignKey("workflow_steps.id"), nullable=False)
    
    # Execution details
    status = Column(Enum(WorkflowStepStatus), default=WorkflowStepStatus.PENDING, nullable=False)
    execution_order = Column(Integer, nullable=False)
    
    # Input/Output
    input_data = Column(JSON)
    output_data = Column(JSON)
    step_metadata = Column(JSON)
    
    # Execution tracking
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Float)
    
    # Error handling
    error_message = Column(Text)
    error_details = Column(JSON)
    retry_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    workflow_execution = relationship("WorkflowExecution", back_populates="step_executions")
    workflow_step = relationship("WorkflowStep")
    
    def __repr__(self):
        return f"<WorkflowStepExecution(id={self.id}, step_id={self.workflow_step_id}, status='{self.status}')>"
