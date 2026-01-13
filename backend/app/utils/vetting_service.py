from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException, status

from app.utils.vetting_state_machine import VettingStateMachine, VettingState
from app.utils.vetting_models import VettingProcess, VettingTransition as VettingTransitionModel
from app.utils.vetting_schemas import (
    VettingRequest,
    VettingTransitionRequest,
    VettingHistoryItem,
)


class VettingService:
    """Service class for managing vetting processes"""
    
    @staticmethod
    def create_vetting(
        db: Session,
        request: VettingRequest,
        created_by: Optional[str] = None
    ) -> VettingProcess:
        """
        Create a new vetting process.
        
        Args:
            db: Database session
            request: Vetting request data
            created_by: User creating the vetting process
            
        Returns:
            Created VettingProcess object
        """
        vetting = VettingProcess(
            entity_type=request.entity_type,
            entity_id=request.entity_id,
            current_state=VettingState.PENDING.value,
            created_by=created_by,
            notes=request.notes,
            metadata=request.initial_data,
        )
        
        db.add(vetting)
        db.commit()
        db.refresh(vetting)
        
        # Create initial transition record
        initial_transition = VettingTransitionModel(
            vetting_process_id=vetting.id,
            from_state=VettingState.PENDING.value,
            to_state=VettingState.PENDING.value,
            reason="Initial creation",
            performed_by=created_by,
            timestamp=datetime.utcnow(),
        )
        db.add(initial_transition)
        db.commit()
        
        return vetting
    
    @staticmethod
    def transition_state(
        db: Session,
        vetting_id: int,
        request: VettingTransitionRequest,
        performed_by: Optional[str] = None
    ) -> VettingProcess:
        """
        Transition a vetting process to a new state.
        
        Args:
            db: Database session
            vetting_id: ID of the vetting process
            request: Transition request data
            performed_by: User performing the transition
            
        Returns:
            Updated VettingProcess object
            
        Raises:
            HTTPException: If vetting not found or transition invalid
        """
        vetting = db.query(VettingProcess).filter(VettingProcess.id == vetting_id).first()
        if not vetting:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vetting process {vetting_id} not found"
            )
        
        current_state = VettingState(vetting.current_state)
        target_state = request.to_state
        
        # Validate transition
        try:
            transition = VettingStateMachine.validate_transition(
                from_state=current_state,
                to_state=target_state,
                reason=request.reason
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        
        # Update vetting process
        vetting.current_state = target_state.value
        vetting.updated_at = datetime.utcnow()
        if request.notes:
            vetting.notes = request.notes
        
        # Create transition record
        transition_record = VettingTransitionModel(
            vetting_process_id=vetting.id,
            from_state=current_state.value,
            to_state=target_state.value,
            reason=request.reason,
            notes=request.notes,
            performed_by=performed_by,
            timestamp=datetime.utcnow(),
            metadata=request.metadata,
        )
        
        db.add(transition_record)
        db.commit()
        db.refresh(vetting)
        
        return vetting
    
    @staticmethod
    def get_vetting(db: Session, vetting_id: int) -> Optional[VettingProcess]:
        """Get a vetting process by ID"""
        return db.query(VettingProcess).filter(VettingProcess.id == vetting_id).first()
    
    @staticmethod
    def get_vetting_by_entity(
        db: Session,
        entity_type: str,
        entity_id: int
    ) -> Optional[VettingProcess]:
        """Get a vetting process by entity type and ID"""
        return db.query(VettingProcess).filter(
            VettingProcess.entity_type == entity_type,
            VettingProcess.entity_id == entity_id
        ).first()
    
    @staticmethod
    def list_vettings(
        db: Session,
        entity_type: Optional[str] = None,
        state: Optional[VettingState] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[VettingProcess]:
        """List vetting processes with optional filters"""
        query = db.query(VettingProcess)
        
        if entity_type:
            query = query.filter(VettingProcess.entity_type == entity_type)
        
        if state:
            query = query.filter(VettingProcess.current_state == state.value)
        
        return query.order_by(desc(VettingProcess.created_at)).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_vetting_history(
        db: Session,
        vetting_id: int
    ) -> List[VettingHistoryItem]:
        """Get complete transition history for a vetting process"""
        transitions = db.query(VettingTransitionModel).filter(
            VettingTransitionModel.vetting_process_id == vetting_id
        ).order_by(VettingTransitionModel.timestamp).all()
        
        return [
            VettingHistoryItem(
                from_state=VettingState(t.from_state),
                to_state=VettingState(t.to_state),
                reason=t.reason,
                performed_by=t.performed_by,
                timestamp=t.timestamp,
                notes=t.notes,
            )
            for t in transitions
        ]
