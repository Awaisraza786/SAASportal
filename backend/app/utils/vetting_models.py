from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.utils.vetting_state_machine import VettingState


class VettingProcess(Base):
    """
    Database model for vetting processes.
    
    Tracks the current state and metadata of vetting workflows.
    """
    
    __tablename__ = "vetting_processes"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(100), nullable=False, index=True)  # e.g., 'user', 'service', 'application'
    entity_id = Column(Integer, nullable=True, index=True)  # ID of the entity being vetted
    
    current_state = Column(String(50), nullable=False, default=VettingState.PENDING.value, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    created_by = Column(String(255), nullable=True)  # User who created the vetting process
    notes = Column(Text, nullable=True)
    metadata = Column(JSON, nullable=True)  # Additional flexible data
    
    # Relationship to transition history
    transitions = relationship("VettingTransition", back_populates="vetting_process", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<VettingProcess(id={self.id}, entity_type={self.entity_type}, state={self.current_state})>"


class VettingTransition(Base):
    """
    Database model for vetting state transitions.
    
    Tracks the complete history of state changes.
    """
    
    __tablename__ = "vetting_transitions"
    
    id = Column(Integer, primary_key=True, index=True)
    vetting_process_id = Column(Integer, ForeignKey("vetting_processes.id"), nullable=False, index=True)
    
    from_state = Column(String(50), nullable=False)
    to_state = Column(String(50), nullable=False)
    
    reason = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    performed_by = Column(String(255), nullable=True)  # User who performed the transition
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    metadata = Column(JSON, nullable=True)  # Additional flexible data
    
    # Relationship back to vetting process
    vetting_process = relationship("VettingProcess", back_populates="transitions")
    
    def __repr__(self):
        return f"<VettingTransition(id={self.id}, {self.from_state} -> {self.to_state})>"
