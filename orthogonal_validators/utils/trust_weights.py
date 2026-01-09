"""
Trust weight discovery for validators.

Track per-validator accuracy over time and learn which validators
to trust in which contexts.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from ..core.validator import Verdict

@dataclass
class ValidatorStats:
    """Statistics for a single validator."""
    correct: int = 0
    incorrect: int = 0
    lone_dissenter_correct: int = 0
    lone_dissenter_incorrect: int = 0
    tie_correct: int = 0
    tie_incorrect: int = 0

    @property
    def accuracy(self) -> float:
        total = self.correct + self.incorrect
        return self.correct / total if total > 0 else 0.0

    @property
    def lone_dissenter_rate(self) -> float:
        total = self.lone_dissenter_correct + self.lone_dissenter_incorrect
        return total / (self.correct + self.incorrect) if (self.correct + self.incorrect) > 0 else 0.0

class TrustWeightTracker:
    """
    Track validator performance and compute trust weights.

    Key insight from GenomeVault:
    - OneHot and Trinucleotide are NEVER the lone dissenter
    - In 2-2 ties, trusting OneHot + Trinucleotide is 95.1% accurate
    - Biophysical is the lone dissenter 65% of the time
    """

    def __init__(self, validator_names: List[str]):
        self.stats: Dict[str, ValidatorStats] = {
            name: ValidatorStats() for name in validator_names
        }
        self.pair_accuracy: Dict[tuple, ValidatorStats] = defaultdict(ValidatorStats)

    def record_outcome(
        self,
        votes: Dict[str, Verdict],
        ground_truth: Verdict
    ):
        """Record an outcome for trust weight learning."""
        for name, vote in votes.items():
            is_correct = (vote == ground_truth)

            if is_correct:
                self.stats[name].correct += 1
            else:
                self.stats[name].incorrect += 1

            # Check for lone dissenter
            other_votes = [v for n, v in votes.items() if n != name]
            if all(v != vote for v in other_votes):
                if is_correct:
                    self.stats[name].lone_dissenter_correct += 1
                else:
                    self.stats[name].lone_dissenter_incorrect += 1

        # Track pair accuracy for tie-breaking
        for name1 in votes:
            for name2 in votes:
                if name1 < name2 and votes[name1] == votes[name2]:
                    pair = (name1, name2)
                    if votes[name1] == ground_truth:
                        self.pair_accuracy[pair].correct += 1
                    else:
                        self.pair_accuracy[pair].incorrect += 1

    def compute_trust_weights(self) -> Dict[str, float]:
        """Compute trust weights based on accumulated statistics."""
        weights = {}

        for name, stats in self.stats.items():
            # Base weight from accuracy
            base_weight = stats.accuracy

            # Penalty for being lone dissenter too often when wrong
            if stats.lone_dissenter_incorrect > 0:
                dissenter_penalty = stats.lone_dissenter_incorrect / (stats.correct + stats.incorrect + 1)
            else:
                dissenter_penalty = 0

            weights[name] = max(0.1, base_weight - dissenter_penalty)

        # Normalize
        max_weight = max(weights.values()) if weights else 1.0
        return {k: v / max_weight for k, v in weights.items()}

    def get_tie_break_order(self) -> List[tuple]:
        """Get pairs ordered by tie-breaking reliability."""
        pairs = []
        for pair, stats in self.pair_accuracy.items():
            if stats.correct + stats.incorrect > 0:
                accuracy = stats.correct / (stats.correct + stats.incorrect)
                pairs.append((pair, accuracy))

        return sorted(pairs, key=lambda x: x[1], reverse=True)
