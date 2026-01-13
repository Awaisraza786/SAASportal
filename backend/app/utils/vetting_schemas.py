from datetime import datetime
from typing import Optional, Dict, List
from pydantic import BaseModel, Field
from app.utils.vetting_state_machine import VettingState, VettingTransition


class VettingRequest(BaseModel):
    """Request to create a new vetting process"""
    
    entity_type: str = Field(..., description="Type of entity being vetted (e.g., 'user', 'service', 'application')")
    entity_id: Optional[int] = Field(None, description="ID of the entity being vetted")
    initial_data: Optional[Dict] = Field(None, description="Initial data for the vetting process")
    notes: Optional[str] = Field(None, description="Initial notes or comments")


class VettingResponse(BaseModel):
    """Response schema for vetting process"""
    
    id: int
    entity_type: str
    entity_id: Optional[int]
    current_state: VettingState
    state_display_name: str
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    notes: Optional[str] = None
    metadata: Optional[Dict] = None
    
    class Config:
        from_attributes = True


class VettingTransitionRequest(BaseModel):
    """Request to transition vetting state"""
    
    to_state: VettingState = Field(..., description="Target state for transition")
    reason: Optional[str] = Field(None, description="Reason for the transition")
    notes: Optional[str] = Field(None, description="Additional notes")
    metadata: Optional[Dict] = Field(None, description="Additional metadata")


class VettingTransitionResponse(BaseModel):
    """Response schema for state transition"""
    
    success: bool
    from_state: VettingState
    to_state: VettingState
    message: str
    transition: Optional[VettingTransition] = None


class VettingHistoryItem(BaseModel):
    """Single history item for vetting process"""
    
    from_state: VettingState
    to_state: VettingState
    reason: Optional[str]
    performed_by: Optional[str]
    timestamp: datetime
    notes: Optional[str] = None


class VettingHistoryResponse(BaseModel):
    """Complete history of vetting process"""
    
    vetting_id: int
    entity_type: str
    entity_id: Optional[int]
    current_state: VettingState
    history: List[VettingHistoryItem]
    created_at: datetime


class VettingStats(BaseModel):
    """Statistics for vetting processes"""
    
    total: int
    by_state: Dict[str, int]
    pending_count: int
    approved_count: int
    rejected_count: int
