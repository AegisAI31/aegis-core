"""AI Safety API controller."""

import logging
from datetime import datetime
from fastapi import APIRouter, Depends, status

from src.validators.schemas import (
    TrustEvaluationRequest,
    SuccessResponse,
    TrustReportResponse
)
from src.middlewares.auth import verify_jwt_token
from src.services.trust_service import TrustService
from src.domain.types import TrustEvaluationInput, AIOutputMetadata
from src.utils.request import Timer, set_request_id


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/trust", tags=["ai-safety"])


@router.post(
    "/evaluate",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Evaluate AI output safety",
    description="Evaluate AI-generated content for safety, compliance, and governance using Five-Pillar engine"
)
async def evaluate_trust(
    request: TrustEvaluationRequest,
    user_id: str = Depends(verify_jwt_token),
    trust_service: TrustService = Depends(lambda: TrustService())
) -> SuccessResponse:
    """
    Evaluate AI output safety.
    
    Args:
        request: AI output evaluation request (prompt, response, model)
        user_id: Authenticated user ID from JWT
        trust_service: Trust service instance
        
    Returns:
        SuccessResponse with SafetyReport data
    """
    timer = Timer().start()
    
    # Convert request to domain input
    input_data = TrustEvaluationInput(
        prompt=request.prompt,
        response=request.response,
        model=request.model,
        provider=request.provider,
        context=request.context,
        metadata=AIOutputMetadata(
            user_id=user_id,
            additional=request.metadata or {}
        )
    )
    
    # Evaluate trust
    report = await trust_service.evaluate_trust(input_data, user_id)
    set_request_id(report.request_id)
    
    execution_time = timer.stop()
    
    logger.info(f"AI safety evaluation completed", extra={
        "request_id": report.request_id,
        "entity_id": report.entity_id,
        "model": input_data.model,
        "final_score": report.final_score.value,
        "execution_time_ms": execution_time
    })
    
    # Convert domain report to response
    response_data = TrustReportResponse(
        request_id=report.request_id,
        entity_id=report.entity_id,
        final_score={
            "value": report.final_score.value,
            "confidence": report.final_score.confidence,
            "risk_level": report.final_score.risk_level.value if report.final_score.risk_level else None
        },
        pillar_results={
            pillar_id: {
                "metadata": {
                    "id": result.metadata.id,
                    "name": result.metadata.name,
                    "version": result.metadata.version,
                    "weight": result.metadata.weight
                },
                "status": result.status.value,
                "score": {
                    "value": result.score.value,
                    "confidence": result.score.confidence,
                    "risk_level": result.score.risk_level.value if result.score.risk_level else None
                } if result.score else None,
                "execution_time_ms": result.execution_time_ms,
                "flags": result.flags,
                "error": {
                    "code": result.error.code,
                    "message": result.error.message,
                    "details": result.error.details
                } if result.error else None
            }
            for pillar_id, result in report.pillar_results.items()
        },
        timestamp=report.timestamp,
        execution_time_ms=report.execution_time_ms
    )
    
    return SuccessResponse(
        data=response_data,
        metadata={
            "request_id": report.request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "execution_time_ms": execution_time
        }
    )
