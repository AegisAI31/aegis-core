"""Request and response schemas for Trust API."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, validator


class TrustEvaluationRequest(BaseModel):
    """Request schema for trust evaluation."""
    
    entity_id: str = Field(..., min_length=1, description="Unique entity identifier")
    entity_type: str = Field(..., min_length=1, description="Entity type")
    data: Dict[str, Any] = Field(..., description="Evaluation data payload")
    
    @validator('entity_id', 'entity_type')
    def validate_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()


class ErrorDetail(BaseModel):
    """Error detail structure."""
    field: Optional[str] = None
    message: str


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    error: Dict[str, Any]


class TrustReportResponse(BaseModel):
    """Trust evaluation report response."""
    request_id: str
    entity_id: str
    final_score: Dict[str, Any]
    pillar_results: Dict[str, Any]
    timestamp: datetime
    execution_time_ms: Optional[float]


class SuccessResponse(BaseModel):
    """Standard success response wrapper."""
    success: bool = True
    data: TrustReportResponse
    metadata: Dict[str, Any]
