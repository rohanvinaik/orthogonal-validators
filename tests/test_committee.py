"""Tests for committee voting logic."""

import pytest
from orthogonal_validators.core.validator import Validator, ValidationResult, Verdict
from orthogonal_validators.core.committee import ValidatorCommittee, ConsensusResult

class MockValidator(Validator):
    """Mock validator for testing."""

    def __init__(self, name: str, decomp_type: str, verdict: Verdict, margin: float):
        self._name = name
        self._decomp_type = decomp_type
        self._verdict = verdict
        self._margin = margin

    @property
    def name(self) -> str:
        return self._name

    @property
    def decomposition_type(self) -> str:
        return self._decomp_type

    def validate(self, item) -> ValidationResult:
        return ValidationResult(
            verdict=self._verdict,
            confidence_margin=self._margin
        )

class TestCommitteeVoting:

    def test_unanimous_high_confidence(self):
        """Test unanimous agreement with high confidence."""
        validators = [
            MockValidator("v1", "type1", Verdict.TRUE, 0.9),
            MockValidator("v2", "type2", Verdict.TRUE, 0.8),
            MockValidator("v3", "type3", Verdict.TRUE, 0.7),
        ]
        committee = ValidatorCommittee(validators)
        result = committee.validate("test")

        assert result.consensus == Verdict.TRUE
        assert result.confidence_level == 'UNANIMOUS'
        assert result.auto_accept == True
        assert result.all_zero_margin == False

    def test_all_zero_margin_triggers_review(self):
        """Test that all-zero margin triggers human review."""
        validators = [
            MockValidator("v1", "type1", Verdict.TRUE, 0.05),
            MockValidator("v2", "type2", Verdict.FALSE, 0.03),
            MockValidator("v3", "type3", Verdict.TRUE, 0.01),
        ]
        committee = ValidatorCommittee(validators, margin_threshold=0.1)
        result = committee.validate("test")

        assert result.confidence_level == 'REVIEW'
        assert result.auto_accept == False
        assert result.all_zero_margin == True
        assert result.needs_review == True

    def test_majority_voting(self):
        """Test majority voting with mixed verdicts."""
        validators = [
            MockValidator("v1", "type1", Verdict.TRUE, 0.8),
            MockValidator("v2", "type2", Verdict.TRUE, 0.7),
            MockValidator("v3", "type3", Verdict.FALSE, 0.6),
        ]
        committee = ValidatorCommittee(validators)
        result = committee.validate("test")

        assert result.consensus == Verdict.TRUE
        assert result.agreement_ratio == 2/3

    def test_orthogonality_validation(self):
        """Test that duplicate decomposition types are rejected."""
        validators = [
            MockValidator("v1", "same_type", Verdict.TRUE, 0.8),
            MockValidator("v2", "same_type", Verdict.TRUE, 0.7),
        ]

        with pytest.raises(ValueError, match="different decomposition types"):
            ValidatorCommittee(validators)
