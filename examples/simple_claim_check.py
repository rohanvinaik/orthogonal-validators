from orthogonal_validators.core.committee import ValidatorCommittee
from orthogonal_validators.validators.semantic import SemanticValidator
from orthogonal_validators.validators.entity import EntityValidator
from orthogonal_validators.validators.syntactic import SyntacticValidator

def main():
    # Create committee
    committee = ValidatorCommittee([
        SemanticValidator(),
        EntityValidator(),
        SyntacticValidator(),
    ])

    # Check a claim
    claim = "Paris is the capital of France."
    print(f"Checking: {claim}")
    result = committee.validate(claim)
    
    print(f"Verdict: {result.consensus}")
    print(f"Auto-accept: {result.auto_accept}")

if __name__ == "__main__":
    main()
