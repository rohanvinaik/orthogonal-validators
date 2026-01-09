"""
Syntactic structure validator.

Validates claims through grammatical structure analysis.
"""

from ..core.validator import Validator, ValidationResult, Verdict

class SyntacticValidator(Validator):
    """
    Validates claims through syntactic structure.

    Approach: Check grammatical structure for well-formedness.
    """

    @property
    def name(self) -> str:
        return "syntactic"

    @property
    def decomposition_type(self) -> str:
        return "syntactic"

    def validate(self, claim: str) -> ValidationResult:
        """Validate claim syntactic structure."""
        # Simple structural checks
        words = claim.split()

        # Check basic structure
        has_subject = len(words) >= 2
        has_verb_phrase = any(w in claim.lower() for w in ['is', 'are', 'was', 'were', 'has', 'have'])
        ends_properly = claim.rstrip()[-1] in '.!?' if claim.strip() else False

        # Check for malformed claims
        weird_patterns = [
            claim.isupper(),  # ALL CAPS
            len(words) < 3,   # Too short
            claim.count('...') > 1,  # Trailing off
        ]

        structure_score = sum([has_subject, has_verb_phrase, ends_properly]) / 3
        penalty = sum(weird_patterns) * 0.2
        final_score = max(0, structure_score - penalty)

        if final_score < 0.3:
            verdict = Verdict.FALSE  # Malformed
            margin = abs(final_score - 0.5) * 2
        else:
            # Well-formed but not sufficient for Truth
            verdict = Verdict.UNCERTAIN
            margin = 0.0

        return ValidationResult(
            verdict=verdict,
            confidence_margin=margin,
            raw_score=final_score,
            metadata={'structure_score': structure_score}
        )
