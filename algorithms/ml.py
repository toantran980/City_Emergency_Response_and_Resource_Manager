from collections import Counter
from functools import lru_cache
from typing import Dict, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline, make_pipeline

from models import Incident, Resource

FALLBACK_PRIORITY = 2

# Small curated baseline set for a deterministic demo model.
MOCK_TRAINING_DATA: List[Tuple[str, int]] = [
    ("huge fire spreading rapidly multiple houses burning", 5),
    ("chemical spill hazardous material in downtown", 5),
    ("major multi car accident on highway", 4),
    ("severe flooding water rising fast", 4),
    ("tornado warning extreme wind", 5),
    ("person trapped in elevator", 3),
    ("minor fender bender no injuries", 2),
    ("suspicious package reported", 3),
    ("cat stuck in tree", 1),
    ("noise complaint loud music", 1),
    ("high surf advisory dangerous currents", 3),
    ("beach hazards statement", 2),
    ("wind advisory strong gusts", 2)
]


@lru_cache(maxsize=1)
def _get_model() -> Pipeline:
    model = make_pipeline(TfidfVectorizer(), MultinomialNB())
    model.fit([text for text, _ in MOCK_TRAINING_DATA], [label for _, label in MOCK_TRAINING_DATA])
    return model


def _normalize_description(description: str) -> str:
    if not description:
        return ""
    return " ".join(str(description).strip().lower().split())


def _fallback_priority(description: str) -> int:
    normalized = _normalize_description(description)
    if not normalized:
        return FALLBACK_PRIORITY

    high_severity_terms = (
        "fire", "explosion", "hazardous", "chemical", "spill", "tornado", "flood", "major", "severe"
    )
    low_severity_terms = ("cat", "noise", "advisory", "minor", "non injury")

    if any(term in normalized for term in high_severity_terms):
        return 4
    if any(term in normalized for term in low_severity_terms):
        return 2
    return FALLBACK_PRIORITY

def predict_priority_nlp(description: str) -> int:
    """Uses a trained NLP model to predict priority (1-5) from text."""
    try:
        normalized = _normalize_description(description)
        if not normalized:
            return FALLBACK_PRIORITY

        prediction = int(_get_model().predict([normalized])[0])
        # Clamp to the supported business range.
        return max(1, min(5, prediction))
    except Exception:
        return _fallback_priority(description)

def predictive_prepositioning(incidents: List[Incident], resources: List[Resource]) -> List[Dict[str, str]]:
    """Recommends prepositioning resources based on historical hotspot frequency."""
    if not incidents or not resources:
        return []

    normalized_incident_zones = [inc.zone.strip() for inc in incidents if getattr(inc, "zone", "").strip()]
    if not normalized_incident_zones:
        return []

    zone_counts = Counter(normalized_incident_zones)
    hotspots = [zone for zone, count in zone_counts.most_common(len(resources))]

    if not hotspots:
        return []

    recommendations = []
    for i, res in enumerate(resources):
        current_zone = res.current_zone.strip() if getattr(res, "current_zone", "") else ""
        target = hotspots[i] if i < len(hotspots) else hotspots[0]
        if current_zone != target:
            recommendations.append({
                "Resource ID": res.id,
                "Type": res.type,
                "Current Zone": current_zone,
                "Recommended Deployment": target,
                "Reason": "High predicted incident density"
            })

    return recommendations
