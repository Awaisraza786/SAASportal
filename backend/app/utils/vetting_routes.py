from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.auth.dependencies import get_current_active_user
from app.utils.vetting_state_machine import VettingState, VettingStateMachine
from app.utils.vetting_schemas import (
    VettingRequest,
    VettingResponse,
    VettingTransitionRequest,
    VettingTransitionResponse,
    VettingHistoryResponse,
    VettingStats,
)
from app.utils.vetting_service import VettingService
from app.utils.vetting_models import VettingProcess

router = APIRouter(prefix="/vetting", tags=["vetting"])


@router.post("/", response_model=VettingResponse, status_code=status.HTTP_201_CREATED)
def create_vetting(
    request: VettingRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """
    Create a new vetting process.
    
    Requires authentication.
    """
    vetting = VettingService.create_vetting(
        db=db,
        request=request,
        created_by=getattr(current_user, "email", None) or "system"
    )
    
    return VettingResponse(
        id=vetting.id,
        entity_type=vetting.entity_type,
        entity_id=vetting.entity_id,
        current_state=VettingState(vetting.current_state),
        state_display_name=VettingStateMachine.get_state_display_name(
            VettingState(vetting.current_state)
        ),
        created_at=vetting.created_at,
        updated_at=vetting.updated_at,
        created_by=vetting.created_by,
        notes=vetting.notes,
        metadata=vetting.metadata,
    )


@router.get("/{vetting_id}", response_model=VettingResponse)
def get_vetting(
    vetting_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Get a vetting process by ID"""
    vetting = VettingService.get_vetting(db, vetting_id)
    if not vetting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vetting process {vetting_id} not found"
        )
    
    return VettingResponse(
        id=vetting.id,
        entity_type=vetting.entity_type,
        entity_id=vetting.entity_id,
        current_state=VettingState(vetting.current_state),
        state_display_name=VettingStateMachine.get_state_display_name(
            VettingState(vetting.current_state)
        ),
        created_at=vetting.created_at,
        updated_at=vetting.updated_at,
        created_by=vetting.created_by,
        notes=vetting.notes,
        metadata=vetting.metadata,
    )


@router.post("/{vetting_id}/transition", response_model=VettingTransitionResponse)
def transition_vetting(
    vetting_id: int,
    request: VettingTransitionRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """
    Transition a vetting process to a new state.
    
    Validates the transition according to state machine rules.
    """
    vetting = VettingService.get_vetting(db, vetting_id)
    if not vetting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vetting process {vetting_id} not found"
        )
    
    current_state = VettingState(vetting.current_state)
    
    # Validate transition
    if not VettingStateMachine.can_transition(current_state, request.to_state):
        valid_states = VettingStateMachine.get_valid_transitions(current_state)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Invalid transition from {current_state.value} to {request.to_state.value}. "
                f"Valid transitions: {[s.value for s in valid_states]}"
            )
        )
    
    # Perform transition
    updated_vetting = VettingService.transition_state(
        db=db,
        vetting_id=vetting_id,
        request=request,
        performed_by=getattr(current_user, "email", None) or "system"
    )
    
    return VettingTransitionResponse(
        success=True,
        from_state=current_state,
        to_state=request.to_state,
        message=f"Successfully transitioned from {current_state.value} to {request.to_state.value}",
        transition=None,  # Could include transition details if needed
    )


@router.get("/{vetting_id}/history", response_model=VettingHistoryResponse)
def get_vetting_history(
    vetting_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Get complete transition history for a vetting process"""
    vetting = VettingService.get_vetting(db, vetting_id)
    if not vetting:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Vetting process {vetting_id} not found"
        )
    
    history = VettingService.get_vetting_history(db, vetting_id)
    
    return VettingHistoryResponse(
        vetting_id=vetting.id,
        entity_type=vetting.entity_type,
        entity_id=vetting.entity_id,
        current_state=VettingState(vetting.current_state),
        history=history,
        created_at=vetting.created_at,
    )


@router.get("/", response_model=List[VettingResponse])
def list_vettings(
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    state: Optional[VettingState] = Query(None, description="Filter by state"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """List vetting processes with optional filters"""
    vettings = VettingService.list_vettings(
        db=db,
        entity_type=entity_type,
        state=state,
        skip=skip,
        limit=limit,
    )
    
    return [
        VettingResponse(
            id=v.id,
            entity_type=v.entity_type,
            entity_id=v.entity_id,
            current_state=VettingState(v.current_state),
            state_display_name=VettingStateMachine.get_state_display_name(
                VettingState(v.current_state)
            ),
            created_at=v.created_at,
            updated_at=v.updated_at,
            created_by=v.created_by,
            notes=v.notes,
            metadata=v.metadata,
        )
        for v in vettings
    ]


@router.get("/stats/summary", response_model=VettingStats)
def get_vetting_stats(
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    """Get statistics about vetting processes"""
    from sqlalchemy import func
    
    query = db.query(VettingProcess)
    if entity_type:
        query = query.filter(VettingProcess.entity_type == entity_type)
    
    total = query.count()
    
    # Count by state
    state_counts = (
        query.with_entities(
            VettingProcess.current_state,
            func.count(VettingProcess.id).label("count")
        )
        .group_by(VettingProcess.current_state)
        .all()
    )
    
    by_state = {state: count for state, count in state_counts}
    
    return VettingStats(
        total=total,
        by_state=by_state,
        pending_count=by_state.get(VettingState.PENDING.value, 0),
        approved_count=by_state.get(VettingState.APPROVED.value, 0),
        rejected_count=by_state.get(VettingState.REJECTED.value, 0),
    )
