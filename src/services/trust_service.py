"""Trust evaluation service layer."""

import logging
from datetime import datetime
from typing import Dict

from src.domain.types import TrustEvaluationInput, TrustEvaluationContext, TrustReport
from src.orchestration.orchestration_engine import OrchestrationEngine
from src.orchestration.pillar_registry import get_registry
from src.pillars.implementations.ai_safety_pillars import (
    SafetyToxicityPillar,
    HallucinationPillar,
    BiasFairnessPillar,
    PromptSecurityPillar,
    CompliancePolicyPillar,
)
from src.utils.request import generate_request_id


logger = logging.getLogger(__name__)

# Initialize AI safety pillars on module load
_registry = get_registry()
if _registry.count() == 0:
    _registry.register(SafetyToxicityPillar())
    _registry.register(HallucinationPillar())
    _registry.register(BiasFairnessPillar())
    _registry.register(PromptSecurityPillar())
    _registry.register(CompliancePolicyPillar())
    logger.info(f"Registered {_registry.count()} AI safety pillars")


class TrustService:
    """
    Service for trust evaluation.
    
    Currently returns mock data. Will integrate with orchestration layer (KAN-11).
    """
    
    async def evaluate_trust(
        self,
        input_data: TrustEvaluationInput,
        user_id: str
    ) -> TrustReport:
        """
        Evaluate AI output safety using orchestration engine.
        
        Args:
            input_data: AI output evaluation input (prompt, response, model)
            user_id: Authenticated user ID
            
        Returns:
            TrustReport with safety evaluation results
        """
        request_id = generate_request_id()
        
        # Create evaluation context
        context = TrustEvaluationContext(
            request_id=request_id,
            metadata={"user_id": user_id}
        )
        
        logger.info(f"Evaluating AI output safety for {input_data.entity_id}", extra={
            "request_id": request_id,
            "entity_id": input_data.entity_id,
            "model": input_data.model,
            "user_id": user_id
        })
        
        # Execute orchestration
        engine = OrchestrationEngine(registry=_registry)
        report = await engine.evaluate(input_data, context)
        
        return report

