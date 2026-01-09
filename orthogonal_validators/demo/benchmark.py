"""
Benchmark script to verify the "Zero Errors in Auto-Accepted Outputs" claim.

Compares Standard Majority Voting vs. Orthogonal Validation.
"""

from dataclasses import dataclass
from typing import List, Tuple
from ..core.committee import ValidatorCommittee
from ..core.validator import Verdict, ValidationResult, Validator
from ..validators.semantic import SemanticValidator
from ..validators.entity import EntityValidator
from ..validators.syntactic import SyntacticValidator

@dataclass
class BenchmarkItem:
    claim: str
    ground_truth: Verdict  # TRUE, FALSE, or UNCERTAIN (ambiguous)
    difficulty: str  # easy, hard, ambiguous

def get_benchmark_dataset() -> List[BenchmarkItem]:
    """Generate a synthetic dataset for benchmarking."""
    return [
        # --- EASY TRUE ---
        BenchmarkItem("Paris is the capital of France.", Verdict.TRUE, "easy"),
        BenchmarkItem("Water is liquid at room temperature.", Verdict.TRUE, "easy"),
        BenchmarkItem("The sun is a star.", Verdict.TRUE, "easy"),
        
        # --- EASY FALSE ---
        BenchmarkItem("Paris is the capital of Germany.", Verdict.FALSE, "easy"),
        BenchmarkItem("Water is a dry solid.", Verdict.FALSE, "easy"),
        BenchmarkItem("The sun is a planet.", Verdict.FALSE, "easy"),

        # --- AMBIGUOUS / NONSENSE (Ground Truth = UNCERTAIN) ---
        # These should be flagged for review. If they are auto-accepted with a wrong verdict, it's an error.
        BenchmarkItem("The colorless green ideas sleep furiously.", Verdict.UNCERTAIN, "ambiguous"),
        BenchmarkItem("The thing is the stuff.", Verdict.UNCERTAIN, "ambiguous"),
        BenchmarkItem("Blue sounds like Tuesday.", Verdict.UNCERTAIN, "ambiguous"),
        
        # --- HARD / CONTRADICTORY (Ground Truth = UNCERTAIN or specific) ---
        # Syntactically correct but semantically weird
        BenchmarkItem("The square circle is round.", Verdict.FALSE, "hard"),
    ]

def run_benchmark():
    print("="*80)
    print("BENCHMARK: ORTHOGONAL VALIDATION vs STANDARD VOTING")
    print("="*80)
    
    dataset = get_benchmark_dataset()
    
    # Setup Committee
    committee = ValidatorCommittee([
        SemanticValidator(),
        EntityValidator(),
        SyntacticValidator(),
    ], margin_threshold=0.1) # Confidence threshold
    
    # Metrics
    total = len(dataset)
    standard_errors = 0
    orthogonal_auto_accepts = 0
    orthogonal_errors = 0 # Errors in auto-accepted items
    orthogonal_reviews = 0
    
    print(f"{'CLAIM':<50} | {'TRUTH':<10} | {'STD VOTE':<10} | {'ORTH VOTE':<10} | {'STATUS':<10}")
    print("-" * 105)
    
    for item in dataset:
        result = committee.validate(item.claim)
        
        # Standard Voting (Naive Majority)
        # Just takes the consensus, ignores confidence/margins
        std_vote = result.consensus
        
        # Check Standard Error
        # If std_vote != truth, it's an error. 
        # Note: If truth is UNCERTAIN, any definitive TRUE/FALSE is an error.
        if item.ground_truth == Verdict.UNCERTAIN:
             if std_vote != Verdict.UNCERTAIN:
                 standard_errors += 1
        elif std_vote != item.ground_truth:
            standard_errors += 1
            
        # Orthogonal Logic
        orth_outcome = "REVIEW"
        if result.auto_accept:
            orth_outcome = result.consensus.name
            orthogonal_auto_accepts += 1
            
            # Check Orthogonal Error (Concept: Zero errors in auto-accepts)
            if item.ground_truth == Verdict.UNCERTAIN:
                 if result.consensus != Verdict.UNCERTAIN:
                     orthogonal_errors += 1
            elif result.consensus != item.ground_truth:
                orthogonal_errors += 1
        else:
            orthogonal_reviews += 1
            
        print(f"{item.claim[:47]:<50} | {item.ground_truth.name:<10} | {std_vote.name:<10} | {orth_outcome:<10} | {result.confidence_level:<10}")

    print("-" * 105)
    print(f"\nRESULTS:")
    print(f"Total Items: {total}")
    print(f"Standard Voting Errors: {standard_errors} ({(standard_errors/total)*100:.1f}%)")
    print(f"Orthogonal Auto-Accept Rate: {(orthogonal_auto_accepts/total)*100:.1f}%")
    print(f"Orthogonal Review Rate: {(orthogonal_reviews/total)*100:.1f}%")
    print(f"Orthogonal Errors in Auto-Accepted: {orthogonal_errors}")
    
    if orthogonal_errors == 0:
        print("\n✅ SUCCESS: Zero errors in auto-accepted items!")
    else:
        print("\n❌ TRAGEDY: Non-zero errors in auto-accepted items.")

if __name__ == "__main__":
    run_benchmark()
