from collections import defaultdict
from typing import Dict, List
import re
from models import Incident


class InvertedIndex:
    def __init__(self) -> None:
        self.index: Dict[str, List[Incident]] = defaultdict(list)

    def build_index(self, incidents: List[Incident]) -> None:
        """Tokenise each incident's type and description and populate the index."""
        self.index.clear()
        for inc in incidents:
            # Tokenize description and type
            text = f"{inc.type} {inc.description}".lower()
            # Simple tokenization: alphanumeric words
            tokens = set(re.findall(r'\b\w+\b', text))
            for token in tokens:
                self.index[token].append(inc)
                
    def search(self, query: str) -> List[Incident]:
        """Return incidents matching all tokens in the query (AND search)."""
        query = query.lower().strip()
        tokens = re.findall(r'\b\w+\b', query)
        
        if not tokens:
            return []
            
        # Get results for first token (use id-based dicts for hashability)
        results_by_id: Dict[str, Incident] = {
            inc.id: inc for inc in self.index.get(tokens[0], [])
        }

        # Intersect with results from other tokens (AND search)
        for token in tokens[1:]:
            token_ids = {inc.id for inc in self.index.get(token, [])}
            results_by_id = {k: v for k, v in results_by_id.items() if k in token_ids}

        return list(results_by_id.values())
