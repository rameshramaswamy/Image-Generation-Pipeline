import enum
import uuid
from sqlalchemy import Column, String, Enum, JSON, DateTime, Integer, Boolean, Index
from sqlalchemy.sql import func
from .session import Base

class JobStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    REFINING = "REFINING"
    MASKING = "MASKING"
    INPAINTING = "INPAINTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"

class GenerationJob(Base):
    __tablename__ = "generation_jobs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, index=True, nullable=False)
    status = Column(Enum(JobStatus), nullable=False, default=JobStatus.QUEUED)
    
    # Metadata for observability
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
    worker_id = Column(String, nullable=True) # Trace which GPU node handled this
    
    # Inputs & Outputs
    payload = Column(JSON, nullable=False)
    output_url = Column(String, nullable=True)
    webhook_url = Column(String, nullable=True)
    
    # Time Tracking (Enterprise SLA)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Indexing for high-concurrency dashboards
    __table_args__ = (Index('ix_job_status_user', 'status', 'user_id'),)