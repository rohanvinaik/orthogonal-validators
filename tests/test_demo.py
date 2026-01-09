"""Smoke tests for demo."""
from orthogonal_validators.demo.claim_verification import create_default_committee

def test_demo_committee_creation():
    committee = create_default_committee()
    assert len(committee.validators) == 3

def test_demo_basic_validation():
    committee = create_default_committee()
    # Should be TRUE
    result = committee.validate("Paris is the capital of France.")
    assert result.auto_accept == True
