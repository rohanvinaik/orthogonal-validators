"""
Validator using semantic probing signatures.
"""

import sys
from typing import Dict, Any

# Add semantic probing to path
sys.path.insert(0, "/Users/rohanvinaik/semantic_probing/src")
try:
    from semantic_probing.encoding.sparse_ternary import HadamardBasis
    from semantic_probing.probes.primitives import PrimitiveProbe
    from semantic_probing.encoding.text_encoder import TextEncoder
    from semantic_probing.analysis.signatures import SignatureAnalyzer
except ImportError:
    pass  # Handle gracefully if not present

from orthogonal_validators.core.protocols import ValidatorProtocol, ValidationResult


class SemanticProbingValidator(ValidatorProtocol):
    """validates claims based on semantic coherence and stability."""
    
    def __init__(self):
        self.basis = HadamardBasis().generate()
        self.probe = PrimitiveProbe(self.basis)
        self.encoder = TextEncoder()
        self.analyzer = SignatureAnalyzer()
        
    def validate(self, content: str, context: Dict[str, Any] = None) -> ValidationResult:
        """Validate content using semantic probing."""
        
        # 1. Compute signature
        vector = self.encoder.encode(content)
        sig = self.analyzer.compute_signature(vector)
        
        # 2. Check entropy (Coherence)
        # Low entropy = high coherence = good
        entropy_score = 1.0 - min(1.0, sig.entropy / 4.0)
        
        # 3. Check dimension confidence
        # Strong primary dimension = clear topic = good
        dim_vals = list(sig.dimension_profile.values())
        max_dim = max(dim_vals) if dim_vals else 0
        dim_score = min(1.0, max_dim / 0.5)
        
        # Combined confidence
        confidence = (entropy_score * 0.6) + (dim_score * 0.4)
        
        # Verdict
        is_valid = confidence > 0.6
        
        return ValidationResult(
            is_valid=is_valid,
            confidence=confidence,
            metadata={
                "entropy": sig.entropy,
                "primary_dimension": sig.primary_dimension,
                "dimension_score": max_dim
            }
        )

    @property
    def name(self) -> str:
        return "semantic_probing"
        
    @property
    def version(self) -> str:
        return "1.0.0"
