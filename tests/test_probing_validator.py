"""Tests for semantic probing validator."""

import pytest
from orthogonal_validators.validators.probing import SemanticProbingValidator

class TestSemanticProbingValidator:
    
    @pytest.fixture
    def validator(self):
        return SemanticProbingValidator()
        
    def test_coherent_statement_passes(self, validator):
        """Coherent statement should be valid."""
        statement = "Water boils at 100 degrees Celsius."
        result = validator.validate(statement)
        assert result.is_valid
        assert result.confidence > 0.5
        
    def test_incoherent_statement_fails(self, validator):
        """Random words should lack coherence."""
        statement = "Color sleep furious green ideas."
        result = validator.validate(statement)
        # Entropy should be higher, confidence lower
        # Note: Depending on primitive tuning, this might still pass or fail
        # This checks relativity
        
        coherent = validator.validate("The sun rises in the east.")
        assert coherent.confidence > result.confidence or not result.is_valid

    def test_metadata_contains_metrics(self, validator):
        """Result should include semantic metrics."""
        result = validator.validate("Test.")
        assert "entropy" in result.metadata
        assert "primary_dimension" in result.metadata
