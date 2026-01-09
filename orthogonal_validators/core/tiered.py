"""
Tiered verification system with confidence-adaptive compute allocation.

Tier 0: Fast single validator (handles ~80% of cases)
Tier 1: Full committee (handles ~20% of cases)
Tier 2: Human review queue (handles ~0.1% of cases)
"""

from dataclasses import dataclass
from typing import List, Optional, Any
from .validator import Validator, ValidationResult, Verdict
from .committee import ValidatorCommittee, ConsensusResult

@dataclass
class TieredResult:
    """Result from tiered verification."""
    verdict: Verdict
    confidence_level: str
    tier_used: int  # 0, 1, or 2
    auto_accept: bool
    details: Optional[ConsensusResult] = None

class TieredVerifier:
    """
    Confidence-adaptive verification system.

    Only invoke expensive verification when cheap verification is uncertain.
    This is confidence-adaptive compute allocation.
    """

    def __init__(
        self,
        fast_validator: Validator,
        committee: ValidatorCommittee,
        tier0_margin_threshold: float = 2.0,
        tier1_all_zero_threshold: float = 0.1
    ):
        """
        Initialize tiered verifier.

        Args:
            fast_validator: Cheap validator for Tier 0 screening
            committee: Full committee for Tier 1 validation
            tier0_margin_threshold: If fast validator margin > this, skip committee
            tier1_all_zero_threshold: Margin below which considered "zero"
        """
        self.fast_validator = fast_validator
        self.committee = committee
        self.tier0_threshold = tier0_margin_threshold
        self.tier1_threshold = tier1_all_zero_threshold

    def verify(self, item: Any) -> TieredResult:
        """
        Verify an item using tiered verification.

        Flow:
        1. Tier 0: Run fast validator
           - If high confidence → return immediately
           - If uncertain → escalate to Tier 1
        2. Tier 1: Run full committee
           - If consensus reached → return
           - If all-zero margin → escalate to Tier 2
        3. Tier 2: Flag for human review
        """
        # Tier 0: Fast screening
        fast_result = self.fast_validator.validate(item)

        if fast_result.confidence_margin >= self.tier0_threshold:
            return TieredResult(
                verdict=fast_result.verdict,
                confidence_level='HIGH',
                tier_used=0,
                auto_accept=True
            )

        # Tier 1: Full committee
        committee_result = self.committee.validate(item)

        if committee_result.all_zero_margin:
            # Tier 2: Human review
            return TieredResult(
                verdict=committee_result.consensus,
                confidence_level='REVIEW',
                tier_used=2,
                auto_accept=False,
                details=committee_result
            )

        return TieredResult(
            verdict=committee_result.consensus,
            confidence_level=committee_result.confidence_level,
            tier_used=1,
            auto_accept=committee_result.auto_accept,
            details=committee_result
        )
