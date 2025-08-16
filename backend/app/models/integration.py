from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base


class IntegrationType(str, enum.Enum):
    GOOGLE_WORKSPACE = "google_workspace"
    SLACK = "slack"
    HUBSPOT = "hubspot"
    STRIPE = "stripe"
    SALESFORCE = "salesforce"
    ZAPIER = "zapier"
    CUSTOM_API = "custom_api"


class IntegrationStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    PENDING_AUTH = "pending_auth"
    EXPIRED = "expired"


class Integration(Base):
    __tablename__ = "integrations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Integration details
    name = Column(String(255), nullable=False)
    type = Column(Enum(IntegrationType), nullable=False)
    description = Column(Text)
    
    # Configuration
    config = Column(JSON)  # Integration-specific configuration
    webhook_url = Column(String(500))
    webhook_secret = Column(String(255))
    
    # Status and permissions
    status = Column(Enum(IntegrationStatus), default=IntegrationStatus.PENDING_AUTH, nullable=False)
    permissions = Column(JSON)  # List of granted permissions
    scopes = Column(JSON)  # OAuth scopes
    
    # Metadata
    last_sync = Column(DateTime(timezone=True))
    sync_frequency = Column(Integer)  # Minutes between syncs
    error_count = Column(Integer, default=0)
    last_error = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="integrations")
    credentials = relationship("APICredential", back_populates="integration")
    
    def __repr__(self):
        return f"<Integration(id={self.id}, name='{self.name}', type='{self.type}')>"
    
    @property
    def is_healthy(self) -> bool:
        """Check if the integration is working properly."""
        return self.status == IntegrationStatus.ACTIVE and self.error_count < 5


class APICredential(Base):
    __tablename__ = "api_credentials"
    
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    
    # Credential details
    credential_type = Column(String(100), nullable=False)  # "oauth_token", "api_key", "webhook_secret"
    key_name = Column(String(255), nullable=False)  # "access_token", "api_key", etc.
    encrypted_value = Column(Text, nullable=False)  # Encrypted credential value
    
    # OAuth specific fields
    refresh_token = Column(Text)
    token_expires_at = Column(DateTime)
    token_type = Column(String(50))  # "Bearer", "Basic", etc.
    
    # Metadata
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime(timezone=True))
    usage_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    integration = relationship("Integration", back_populates="credentials")
    
    def __repr__(self):
        return f"<APICredential(id={self.id}, type='{self.credential_type}', key='{self.key_name}')>"
    
    @property
    def is_expired(self) -> bool:
        """Check if the OAuth token is expired."""
        if not self.token_expires_at:
            return False
        from datetime import datetime
        return datetime.utcnow() > self.token_expires_at
    
    @property
    def needs_refresh(self) -> bool:
        """Check if the OAuth token needs to be refreshed soon."""
        if not self.token_expires_at:
            return False
        from datetime import datetime, timedelta
        # Refresh if expires within 1 hour
        return datetime.utcnow() > (self.token_expires_at - timedelta(hours=1))

