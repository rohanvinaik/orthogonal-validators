"""
Simple heuristic validators for Tier 0 fast screening.
"""

from ..core.validator import Validator, ValidationResult, Verdict

class LengthHeuristicValidator(Validator):
    """Fast validator based on claim length."""

    @property
    def name(self) -> str:
        return "length_heuristic"

    @property
    def decomposition_type(self) -> str:
        return "heuristic_length"

    def validate(self, claim: str) -> ValidationResult:
        """Check if claim has reasonable length."""
        word_count = len(claim.split())

        if 5 <= word_count <= 50:
            return ValidationResult(
                verdict=Verdict.UNCERTAIN,  # Length doesn't determine truth
                confidence_margin=1.0,  # High confidence it's well-formed
                metadata={'word_count': word_count}
            )
        else:
            return ValidationResult(
                verdict=Verdict.UNCERTAIN,
                confidence_margin=0.2,  # Low confidence - unusual length
                metadata={'word_count': word_count, 'flag': 'unusual_length'}
            )

class QuestionMarkValidator(Validator):
    """Detect if claim is actually a question."""

    @property
    def name(self) -> str:
        return "question_detector"

    @property
    def decomposition_type(self) -> str:
        return "heuristic_question"

    def validate(self, claim: str) -> ValidationResult:
        """Check if claim is a question (can't be true/false)."""
        is_question = claim.strip().endswith('?') or claim.lower().startswith(('what', 'why', 'how', 'when', 'where', 'who'))

        if is_question:
            return ValidationResult(
                verdict=Verdict.UNCERTAIN,
                confidence_margin=0.0,  # Can't verify a question
                metadata={'is_question': True}
            )
        else:
            return ValidationResult(
                verdict=Verdict.UNCERTAIN,  # Doesn't determine truth
                confidence_margin=1.0,  # High confidence it's a claim
                metadata={'is_question': False}
            )
