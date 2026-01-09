"""
Base validator protocol for orthogonal validators.

Key design: Each validator returns BOTH a verdict AND a confidence margin.
The margin is what enables the "all-zero margin" detection.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional
from enum import Enum

class Verdict(Enum):
    """Possible verdicts from a validator."""
    TRUE = "true"
    FALSE = "false"
    UNCERTAIN = "uncertain"

@dataclass
class ValidationResult:
    """Result from a single validator."""
    verdict: Verdict
    confidence_margin: float  # 0.0 = no confidence, higher = more confident
    raw_score: Optional[float] = None  # Optional raw score for debugging
    metadata: Optional[dict] = None  # Validator-specific metadata

class Validator(ABC):
    """
    Base class for orthogonal validators.

    Each validator must:
    1. Use a structurally different approach to validation
    2. Return BOTH a verdict AND a confidence margin
    3. Be statistically independent from other validators
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this validator."""
        pass

    @property
    @abstractmethod
    def decomposition_type(self) -> str:
        """
        What aspect of the input this validator examines.
        E.g., 'semantic', 'entity', 'syntactic', 'factual'
        """
        pass

    @abstractmethod
    def validate(self, item: Any) -> ValidationResult:
        """
        Validate an item and return verdict + confidence.

        Args:
            item: The item to validate (e.g., a claim string)

        Returns:
            ValidationResult with verdict and confidence_margin
        """
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"
