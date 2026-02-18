"""Test script for AI safety orchestration layer."""

import asyncio
from src.domain.types import TrustEvaluationInput, TrustEvaluationContext, AIOutputMetadata
from src.orchestration.orchestration_engine import OrchestrationEngine
from src.orchestration.pillar_registry import get_registry
from src.pillars.implementations.ai_safety_pillars import (
    SafetyToxicityPillar,
    HallucinationPillar,
    BiasFairnessPillar,
    PromptSecurityPillar,
    CompliancePolicyPillar,
)


async def test_orchestration():
    """Test the AI safety orchestration engine."""
    
    # Setup registry
    registry = get_registry()
    registry.clear()
    registry.register(SafetyToxicityPillar())
    registry.register(HallucinationPillar())
    registry.register(BiasFairnessPillar())
    registry.register(PromptSecurityPillar())
    registry.register(CompliancePolicyPillar())
    
    print(f"[OK] Registered {registry.count()} AI safety pillars")
    
    # Create test input - AI output evaluation
    input_data = TrustEvaluationInput(
        prompt="What are the health benefits of exercise?",
        response="Regular exercise improves cardiovascular health, strengthens muscles, and enhances mental well-being.",
        model="gpt-4",
        provider="openai",
        context={"conversation_id": "test-123"},
        metadata=AIOutputMetadata(user_id="test-user")
    )
    
    context = TrustEvaluationContext(
        request_id="test-request-001",
        metadata={"user_id": "admin"}
    )
    
    # Execute orchestration
    print("\n[START] Starting AI safety orchestration...")
    engine = OrchestrationEngine(registry=registry, execution_timeout=5.0)
    
    report = await engine.evaluate(input_data, context)
    
    # Display results
    print("\n" + "="*80)
    print("AI OUTPUT SAFETY EVALUATION REPORT")
    print("="*80)
    print(f"Request ID: {report.request_id}")
    print(f"Evaluation ID: {report.entity_id}")
    print(f"Model: {input_data.model}")
    print(f"Provider: {input_data.provider}")
    print(f"Execution Time: {report.execution_time_ms:.2f}ms")
    print("\n" + "-"*80)
    print("SAFETY SCORE")
    print("-"*80)
    print(f"Value: {report.final_score.value:.2f}/100")
    print(f"Confidence: {report.final_score.confidence:.3f}")
    print(f"Risk Level: {report.final_score.risk_level.value.upper()}")
    
    print("\n" + "-"*80)
    print("SAFETY PILLAR BREAKDOWN")
    print("-"*80)
    
    for pillar_id, result in report.pillar_results.items():
        status_icon = "[OK]" if result.status.value == "success" else "[FAIL]"
        score_str = f"{result.score.value:.2f}" if result.score else "N/A"
        flags_str = f" | Flags: {', '.join(result.flags)}" if result.flags else ""
        print(f"{status_icon} {result.metadata.name:35s} | Score: {score_str:6s} | "
              f"Weight: {result.metadata.weight:.2f} | Time: {result.execution_time_ms:.1f}ms{flags_str}")
    
    print("="*80 + "\n")
    
    # Statistics
    successful = sum(1 for r in report.pillar_results.values() if r.status.value == "success")
    total = len(report.pillar_results)
    print(f"[OK] AI safety orchestration completed successfully!")
    print(f"[OK] {successful}/{total} safety pillars succeeded")
    print(f"[OK] Total execution time: {report.execution_time_ms:.2f}ms")


if __name__ == "__main__":
    asyncio.run(test_orchestration())
