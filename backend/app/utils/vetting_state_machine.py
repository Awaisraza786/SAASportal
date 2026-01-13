from enum import Enum
from typing import Dict, List, Optional, Set
from datetime import datetime
from pydantic import BaseModel, Field


class VettingState(str, Enum):
    """Vetting process states"""
    
    PENDING = "pending"           # Initial state - awaiting review
    IN_REVIEW = "in_review"        # Currently being reviewed
    APPROVED = "approved"          # Vetting passed
    REJECTED = "rejected"         # Vetting failed
    REQUIRES_CHANGES = "requires_changes"  # Needs modifications before approval
    SUSPENDED = "suspended"       # Temporarily suspended
    ARCHIVED = "archived"         # Archived/completed


class VettingTransition(BaseModel):
    """Represents a state transition"""
    
    from_state: VettingState
    to_state: VettingState
    reason: Optional[str] = None
    performed_by: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict] = None


class VettingStateMachine:
    """
    State machine for vetting processes with validation and transition tracking.
    
    Defines valid state transitions and enforces business rules.
    """
    
    # Define valid transitions: {from_state: {to_state1, to_state2, ...}}
    VALID_TRANSITIONS: Dict[VettingState, Set[VettingState]] = {
        VettingState.PENDING: {
            VettingState.IN_REVIEW,
            VettingState.APPROVED,  # Auto-approve possible
            VettingState.REJECTED,  # Auto-reject possible
        },
        VettingState.IN_REVIEW: {
            VettingState.APPROVED,
            VettingState.REJECTED,
            VettingState.REQUIRES_CHANGES,
            VettingState.PENDING,  # Can go back to pending
        },
        VettingState.REQUIRES_CHANGES: {
            VettingState.PENDING,  # Resubmit after changes
            VettingState.IN_REVIEW,  # Review changes
            VettingState.REJECTED,  # Reject if changes insufficient
        },
        VettingState.APPROVED: {
            VettingState.SUSPENDED,  # Can suspend approved items
            VettingState.ARCHIVED,  # Can archive approved items
        },
        VettingState.REJECTED: {
            VettingState.PENDING,  # Can resubmit after rejection
            VettingState.ARCHIVED,  # Can archive rejected items
        },
        VettingState.SUSPENDED: {
            VettingState.APPROVED,  # Re-activate
            VettingState.REJECTED,  # Reject after suspension
            VettingState.ARCHIVED,  # Archive suspended items
        },
        VettingState.ARCHIVED: {
            # Archived is terminal - no transitions allowed
        },
    }
    
    # States that are considered "active" (not terminal)
    ACTIVE_STATES: Set[VettingState] = {
        VettingState.PENDING,
        VettingState.IN_REVIEW,
        VettingState.APPROVED,
        VettingState.REQUIRES_CHANGES,
        VettingState.SUSPENDED,
    }
    
    # Terminal states (no further transitions)
    TERMINAL_STATES: Set[VettingState] = {
        VettingState.ARCHIVED,
    }
    
    @classmethod
    def can_transition(cls, from_state: VettingState, to_state: VettingState) -> bool:
        """
        Check if a transition from one state to another is valid.
        
        Args:
            from_state: Current state
            to_state: Desired state
            
        Returns:
            True if transition is valid, False otherwise
        """
        if from_state == to_state:
            return True  # Same state is always valid (no-op)
        
        allowed_states = cls.VALID_TRANSITIONS.get(from_state, set())
        return to_state in allowed_states
    
    @classmethod
    def get_valid_transitions(cls, current_state: VettingState) -> List[VettingState]:
        """
        Get list of valid next states from current state.
        
        Args:
            current_state: Current state
            
        Returns:
            List of valid next states
        """
        return list(cls.VALID_TRANSITIONS.get(current_state, set()))
    
    @classmethod
    def is_terminal(cls, state: VettingState) -> bool:
        """
        Check if a state is terminal (no further transitions allowed).
        
        Args:
            state: State to check
            
        Returns:
            True if state is terminal, False otherwise
        """
        return state in cls.TERMINAL_STATES
    
    @classmethod
    def is_active(cls, state: VettingState) -> bool:
        """
        Check if a state is active (not terminal).
        
        Args:
            state: State to check
            
        Returns:
            True if state is active, False otherwise
        """
        return state in cls.ACTIVE_STATES
    
    @classmethod
    def validate_transition(
        cls,
        from_state: VettingState,
        to_state: VettingState,
        reason: Optional[str] = None
    ) -> VettingTransition:
        """
        Validate and create a transition object.
        
        Args:
            from_state: Current state
            to_state: Desired state
            reason: Optional reason for transition
            
        Returns:
            VettingTransition object
            
        Raises:
            ValueError: If transition is invalid
        """
        if not cls.can_transition(from_state, to_state):
            valid_states = cls.get_valid_transitions(from_state)
            raise ValueError(
                f"Invalid transition from {from_state.value} to {to_state.value}. "
                f"Valid transitions: {[s.value for s in valid_states]}"
            )
        
        return VettingTransition(
            from_state=from_state,
            to_state=to_state,
            reason=reason,
            timestamp=datetime.utcnow()
        )
    
    @classmethod
    def get_state_display_name(cls, state: VettingState) -> str:
        """
        Get human-readable display name for a state.
        
        Args:
            state: State enum value
            
        Returns:
            Display name string
        """
        display_names = {
            VettingState.PENDING: "Pending Review",
            VettingState.IN_REVIEW: "In Review",
            VettingState.APPROVED: "Approved",
            VettingState.REJECTED: "Rejected",
            VettingState.REQUIRES_CHANGES: "Requires Changes",
            VettingState.SUSPENDED: "Suspended",
            VettingState.ARCHIVED: "Archived",
        }
        return display_names.get(state, state.value)
