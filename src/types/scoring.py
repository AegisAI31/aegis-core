"""Scoring types and models for trust evaluation."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class RiskLevel(Enum):
    """Risk classification levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"


@dataclass(frozen=True)
class TrustScore:
    """
    Normalized trust score with confidence and risk classification.
    
    Attributes:
        value: Normalized score (0-100)
        confidence: Confidence level (0.0-1.0)
        risk_level: Optional risk classification
    """
    value: float
    confidence: float
    risk_level: Optional[RiskLevel] = None
    
    def __post_init__(self):
        if not 0 <= self.value <= 100:
            raise ValueError("Score must be between 0 and 100")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")


@dataclass(frozen=True)
class WeightedScore:
    """
    Score with associated weight for aggregation.
    
    Attributes:
        score: The trust score
        weight: Weight for aggregation (0.0-1.0)
    """
    score: TrustScore
    weight: float
    
    def __post_init__(self):
        if not 0.0 <= self.weight <= 1.0:
            raise ValueError("Weight must be between 0.0 and 1.0")
