"""
Committee voting logic for orthogonal validators.

Adapted from GenomeVault's clinical committee system.
Reference: genomevault/hdv_validation/hdc_experimentation/shared/clinical_encoders/committee.py
"""

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from .validator import Validator, ValidationResult, Verdict

@dataclass
class ConsensusResult:
    """Result from committee voting."""
    consensus: Verdict
    confidence_level: str  # 'UNANIMOUS', 'STRONG', 'MAJORITY', 'CONFLICT', 'REVIEW'
    agreement_ratio: float
    weighted_agreement: float
    auto_accept: bool
    needs_review: bool
    votes: Dict[str, Verdict] = field(default_factory=dict)
    margins: Dict[str, float] = field(default_factory=dict)
    all_zero_margin: bool = False

class ValidatorCommittee:
    """
    Committee of orthogonal validators with confidence-aware voting.

    Key insight: When ALL validators have zero confidence margin,
    that signals inherent ambiguity - escalate to human review.
    """

    def __init__(
        self,
        validators: List[Validator],
        margin_threshold: float = 0.1,
        trust_weights: Optional[Dict[str, float]] = None
    ):
        """
        Initialize committee.

        Args:
            validators: List of orthogonal validators
            margin_threshold: Below this margin, considered "low confidence"
            trust_weights: Optional per-validator trust weights (learned from data)
        """
        self.validators = {v.name: v for v in validators}
        self.margin_threshold = margin_threshold
        self.trust_weights = trust_weights or {v.name: 1.0 for v in validators}

        # Validate orthogonality (different decomposition types)
        decomposition_types = [v.decomposition_type for v in validators]
        if len(decomposition_types) != len(set(decomposition_types)):
            raise ValueError(
                "Validators should use different decomposition types for true orthogonality. "
                f"Got: {decomposition_types}"
            )

    def validate(self, item) -> ConsensusResult:
        """
        Validate an item using committee voting.

        Returns:
            ConsensusResult with consensus and confidence
        """
        votes = {}
        margins = {}

        # Collect votes from all validators
        for name, validator in self.validators.items():
            result = validator.validate(item)
            votes[name] = result.verdict
            margins[name] = result.confidence_margin

        # THE KEY INSIGHT: All-zero margin = inherent ambiguity
        all_zero_margin = all(m < self.margin_threshold for m in margins.values())

        if all_zero_margin:
            # Don't guess - flag for human review
            return ConsensusResult(
                consensus=self._majority_vote(votes),  # Best guess for review queue
                confidence_level='REVIEW',
                agreement_ratio=self._agreement_ratio(votes),
                weighted_agreement=0.0,
                auto_accept=False,
                needs_review=True,
                votes=votes,
                margins=margins,
                all_zero_margin=True
            )

        # At least one validator has confidence - use margin-weighted voting
        return self._compute_consensus(votes, margins)

    def _compute_consensus(
        self,
        votes: Dict[str, Verdict],
        margins: Dict[str, float]
    ) -> ConsensusResult:
        """Compute weighted consensus from votes and margins."""
        n_voters = len(votes)

        # Determine winner by weighted sum of margins
        weighted_votes = {}
        for name, vote in votes.items():
            weight = margins[name] * self.trust_weights.get(name, 1.0)
            weighted_votes[vote] = weighted_votes.get(vote, 0.0) + weight

        if sum(weighted_votes.values()) == 0:
            # Fallback to count if all margins are 0
            vote_counts = Counter(votes.values())
            winner, winner_count = vote_counts.most_common(1)[0]
        else:
            winner = max(weighted_votes, key=weighted_votes.get)

        # Calculate raw agreement using the weighted winner
        vote_counts = Counter(votes.values())
        winner_count = sum(1 for v in votes.values() if v == winner)
        agreement = winner_count / n_voters

        # Confidence levels
        if agreement == 1.0:
            confidence_level = 'UNANIMOUS'
        elif agreement >= 0.75:
            confidence_level = 'STRONG'
        elif agreement > 0.5:
            confidence_level = 'MAJORITY'
        else:
            confidence_level = 'CONFLICT'

        # Margin-weighted agreement
        total_margin = sum(margins.values())
        if total_margin > 0:
            weighted_agreement = sum(
                margins[name] * self.trust_weights.get(name, 1.0)
                for name, vote in votes.items() if vote == winner
            ) / (total_margin * max(self.trust_weights.values()))
        else:
            weighted_agreement = agreement

        # Handle ties with margin weighting
        if confidence_level == 'CONFLICT' and len(vote_counts) == 2:
            weighted_votes = {}
            for name, vote in votes.items():
                weight = margins[name] * self.trust_weights.get(name, 1.0)
                weighted_votes[vote] = weighted_votes.get(vote, 0) + weight

            winner = max(weighted_votes, key=weighted_votes.get)
            winner_weight = weighted_votes[winner]
            second_best = sorted(weighted_votes.values(), reverse=True)[1]

            if winner_weight > second_best * 1.5:
                confidence_level = 'MAJORITY'

        # Determine auto-accept
        needs_review = (
            confidence_level == 'CONFLICT' or
            weighted_agreement < 0.5
        )

        return ConsensusResult(
            consensus=winner,
            confidence_level=confidence_level,
            agreement_ratio=agreement,
            weighted_agreement=weighted_agreement,
            auto_accept=not needs_review,
            needs_review=needs_review,
            votes=votes,
            margins=margins,
            all_zero_margin=False
        )

    def _majority_vote(self, votes: Dict[str, Verdict]) -> Verdict:
        """Simple majority vote (for review queue best-guess)."""
        return Counter(votes.values()).most_common(1)[0][0]

    def _agreement_ratio(self, votes: Dict[str, Verdict]) -> float:
        """Compute agreement ratio."""
        if not votes:
            return 0.0
        counts = Counter(votes.values())
        return counts.most_common(1)[0][1] / len(votes)
