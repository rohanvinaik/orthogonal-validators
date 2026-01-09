"""
Entity grounding validator.

Validates claims by grounding entities to known facts.
"""

from ..core.validator import Validator, ValidationResult, Verdict

class EntityValidator(Validator):
    """
    Validates claims through entity grounding.

    Approach: Extract entities and verify against knowledge base.
    """

    @property
    def name(self) -> str:
        return "entity"

    @property
    def decomposition_type(self) -> str:
        return "entity"

    def __init__(self, knowledge_base: dict = None):
        """
        Initialize entity validator.

        Args:
            knowledge_base: Dict of known entities and facts
        """
        self.kb = knowledge_base or self._default_kb()

    def _default_kb(self) -> dict:
        """Simple knowledge base for demo."""
        return {
            'paris': {'country': 'france', 'type': 'city'},
            'berlin': {'country': 'germany', 'type': 'city'},
            'france': {'capital': 'paris', 'type': 'country'},
            'germany': {'capital': 'berlin', 'type': 'country'},
            'earth': {'type': 'planet'},
            'sun': {'type': 'star'},
            'water': {'formula': 'h2o', 'states': ['liquid']},
            'ice': {'formula': 'h2o', 'states': ['solid']},
        }

    def validate(self, claim: str) -> ValidationResult:
        """Validate claim by entity grounding."""
        claim_lower = claim.lower()

        grounded_entities = 0
        verified_facts = 0
        contradicted_facts = 0

        # Simple entity extraction
        for entity, facts in self.kb.items():
            if entity in claim_lower:
                grounded_entities += 1

                # Check if claim makes assertions about this entity
                for fact_key, fact_value in facts.items():
                    if isinstance(fact_value, str) and fact_value in claim_lower:
                        verified_facts += 1
                    elif isinstance(fact_value, list):
                        # Verification
                        for item in fact_value:
                            if isinstance(item, str) and item in claim_lower:
                                verified_facts += 1
                        
                        # Contradiction (exclusive list assumption for demo)
                        if fact_key == 'states':
                            all_states = {'solid', 'liquid', 'gas'}
                            for state in all_states:
                                if state not in fact_value and state in claim_lower:
                                    contradicted_facts += 1
                    elif fact_key == 'country':
                        # e.g. "Paris is in Germany" (Paris country is France)
                        # Check if claim mentions a DIFFERENT country
                        for other_entity, other_facts in self.kb.items():
                            if other_entity != fact_value and other_entity in claim_lower:
                                if other_facts.get('type') == 'country':
                                    contradicted_facts += 1

                    elif fact_key == 'type':
                         # e.g. "Sun is a planet" (Sun type is star)
                         known_types = set(f.get('type') for f in self.kb.values() if f.get('type'))
                         for t in known_types:
                             if t != fact_value and t in claim_lower:
                                 contradicted_facts += 1

                    if fact_key == 'capital':
                        # e.g., "Paris is the capital of Germany" would contradict
                        for other_entity, other_facts in self.kb.items():
                            if other_entity != entity and other_entity in claim_lower:
                                if other_facts.get('type') == 'country' and fact_value in claim_lower:
                                    if other_entity != facts.get('country', ''):
                                        contradicted_facts += 1

        # Compute verdict
        if grounded_entities == 0:
            # Can't ground any entities - uncertain
            return ValidationResult(
                verdict=Verdict.UNCERTAIN,
                confidence_margin=0.0,
                metadata={'grounded': 0, 'verified': 0}
            )

        if contradicted_facts > 0:
            return ValidationResult(
                verdict=Verdict.FALSE,
                confidence_margin=min(1.0, contradicted_facts * 0.5),
                metadata={'grounded': grounded_entities, 'contradictions': contradicted_facts}
            )

        if verified_facts > 0:
            return ValidationResult(
                verdict=Verdict.TRUE,
                confidence_margin=min(1.0, verified_facts * 0.3),
                metadata={'grounded': grounded_entities, 'verified': verified_facts}
            )

        return ValidationResult(
            verdict=Verdict.UNCERTAIN,
            confidence_margin=0.1,
            metadata={'grounded': grounded_entities}
        )
