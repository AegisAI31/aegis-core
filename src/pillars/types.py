"""Pillar-specific types and result models."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class PillarStatus(Enum):
    """Execution status of a pillar."""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"
    SKIPPED = "skipped"


@dataclass(frozen=True)
class PillarMetadata:
    """
    Metadata identifying a pillar implementation.
    
    Attributes:
        id: Unique pillar identifier
        name: Human-readable pillar name
        version: Semantic version string
        weight: Default scoring weight (0.0-1.0)
    """
    id: str
    name: str
    version: str
    weight: float
    
    def __post_init__(self):
        if not 0.0 <= self.weight <= 1.0:
            raise ValueError("Weight must be between 0.0 and 1.0")


@dataclass
class PillarError:
    """
    Error information for pillar execution failures.
    
    Attributes:
        code: Error code
        message: Human-readable error message
        details: Additional error context
    """
    code: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PillarResult:
    """
    Result from a single pillar evaluation.
    
    Attributes:
        metadata: Pillar identification metadata
        status: Execution status
        score: Trust score (None if failed)
        execution_time_ms: Execution duration in milliseconds
        error: Error information if status is FAILED or PARTIAL
        details: Additional result details
    """
    metadata: PillarMetadata
    status: PillarStatus
    score: Optional['TrustScore']  # Forward reference
    execution_time_ms: float
    error: Optional[PillarError] = None
    details: Dict[str, Any] = field(default_factory=dict)
