"""Core domain types for trust evaluation."""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
from datetime import datetime


@dataclass
class TrustEvaluationInput:
    """
    Input data for trust evaluation.
    
    Attributes:
        entity_id: Unique identifier of the entity being evaluated
        entity_type: Type of entity (e.g., 'user', 'transaction', 'device')
        data: Raw data payload for evaluation
        timestamp: Evaluation request timestamp
    """
    entity_id: str
    entity_type: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TrustEvaluationContext:
    """
    Execution context for trust evaluation.
    
    Attributes:
        request_id: Unique request identifier for tracing
        metadata: Additional context metadata
        config: Runtime configuration overrides
    """
    request_id: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustReport:
    """
    Complete trust evaluation report.
    
    Attributes:
        request_id: Request identifier
        entity_id: Evaluated entity identifier
        final_score: Aggregated final trust score
        pillar_results: Results from each pillar
        timestamp: Report generation timestamp
        execution_time_ms: Total execution time in milliseconds
    """
    request_id: str
    entity_id: str
    final_score: 'TrustScore'  # Forward reference
    pillar_results: Dict[str, 'PillarResult']  # Forward reference
    timestamp: datetime = field(default_factory=datetime.utcnow)
    execution_time_ms: Optional[float] = None
