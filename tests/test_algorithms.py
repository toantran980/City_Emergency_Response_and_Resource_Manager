import pytest
from models import CityMap, Incident, Resource
from algorithms.routing import dijkstra, a_star_search
from algorithms.mst import kruskal
from algorithms.compression import huffman_encoding, huffman_decoding
from algorithms.scheduling import activity_selection, knapsack_scheduling
from algorithms.searching import kmp_search
from algorithms.sorting import merge_sort_incidents
from algorithms.inverted_index import InvertedIndex
from algorithms.ml import predict_priority_nlp, predictive_prepositioning


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def simple_city() -> CityMap:
    city = CityMap()
    city.add_edge("A", "B", 5)
    city.add_edge("B", "C", 10)
    city.add_edge("A", "C", 20)
    city.set_location("A", 0, 0)
    city.set_location("B", 0, 5)
    city.set_location("C", 0, 15)
    return city


@pytest.fixture
def sample_incidents():
    return [
        Incident("INC001", "Fire",    "North", 0, 3, 5, "Major structural fire at residential complex."),
        Incident("INC002", "Medical", "Downtown", 1, 1, 4, "Heart attack reported at central station."),
        Incident("INC003", "Traffic", "Airport",  2, 2, 2, "Minor fender bender causing traffic backup."),
        Incident("INC004", "Hazmat",  "Industrial", 0, 5, 5, "Chemical spill requires immediate containment."),
        Incident("INC005", "Rescue",  "West",   3, 4, 3, "Person trapped in elevator during power outage."),
    ]


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------

def test_dijkstra(simple_city):
    path, cost = dijkstra(simple_city, "A", "C")
    assert cost == 15
    assert path == ["A", "B", "C"]


def test_a_star(simple_city):
    path, cost = a_star_search(simple_city, "A", "C")
    assert cost == 15
    assert path == ["A", "B", "C"]


def test_a_star_priority_update_regression():
    city = CityMap()
    city.add_edge("A", "Z", 1)
    city.add_edge("A", "X", 100)
    city.add_edge("A", "Y", 2)
    city.add_edge("Z", "E", 10)
    city.add_edge("Y", "X", 1)
    city.add_edge("X", "E", 1)

    # Keep location heuristic at zero by not setting node coordinates.
    # This exposes a stale-priority bug if decreased keys are not re-queued.
    path, cost = a_star_search(city, "A", "E")
    assert cost == 4
    assert path == ["A", "Y", "X", "E"]


def test_routing_no_path():
    isolated = CityMap()
    isolated.add_edge("X", "Y", 1)
    isolated.nodes.add("Z")
    isolated.graph["Z"] = {}
    path, cost = dijkstra(isolated, "X", "Z")
    assert path == []
    assert cost == float("inf")


# ---------------------------------------------------------------------------
# MST
# ---------------------------------------------------------------------------

def test_mst():
    city = CityMap()
    city.add_edge("A", "B", 1)
    city.add_edge("B", "C", 2)
    city.add_edge("A", "C", 4)
    mst, total_cost = kruskal(city)
    assert total_cost == 3
    assert len(mst) == 2


# ---------------------------------------------------------------------------
# Compression
# ---------------------------------------------------------------------------

def test_huffman_roundtrip():
    text = "massive fire breaking out in the downtown apartment building"
    encoded, codes = huffman_encoding(text)
    assert encoded is not None
    assert codes is not None
    decoded = huffman_decoding(encoded, codes)
    assert decoded == text


def test_huffman_empty_string():
    encoded, codes = huffman_encoding("")
    assert encoded == ""
    assert codes is None


def test_huffman_single_char():
    encoded, codes = huffman_encoding("aaaa")
    assert encoded is not None
    decoded = huffman_decoding(encoded, codes)
    assert decoded == "aaaa"


# ---------------------------------------------------------------------------
# Scheduling
# ---------------------------------------------------------------------------

def test_activity_selection(sample_incidents):
    selected = activity_selection(sample_incidents)
    # No two selected incidents should overlap
    sorted_sel = sorted(selected, key=lambda i: i.start_time)
    for idx in range(len(sorted_sel) - 1):
        assert sorted_sel[idx].end_time <= sorted_sel[idx + 1].start_time


def test_activity_selection_empty():
    assert activity_selection([]) == []


def test_knapsack_scheduling(sample_incidents):
    selected, total_val = knapsack_scheduling(sample_incidents, max_hours=5)
    # Total duration of selected must not exceed max_hours
    total_dur = sum(inc.duration for inc in selected)
    assert total_dur <= 5
    # Priority sum must match returned total_val
    assert sum(inc.priority for inc in selected) == total_val


def test_knapsack_zero_hours(sample_incidents):
    selected, total_val = knapsack_scheduling(sample_incidents, max_hours=0)
    assert selected == []
    assert total_val == 0


def test_knapsack_fractional_durations_respect_capacity():
    incidents = [
        Incident("INC101", "Medical", "Central", 0, 1.6, 5, "Critical patient transport."),
        Incident("INC102", "Traffic", "East", 0, 1.6, 4, "Pile-up cleanup support."),
        Incident("INC103", "Rescue", "West", 0, 3.0, 5, "Single long rescue operation."),
    ]

    selected, total_val = knapsack_scheduling(incidents, max_hours=3)
    assert total_val == 5
    assert sum(inc.duration for inc in selected) <= 3


def test_knapsack_negative_hours_raises(sample_incidents):
    with pytest.raises(ValueError):
        knapsack_scheduling(sample_incidents, max_hours=-1)


# ---------------------------------------------------------------------------
# Searching (KMP)
# ---------------------------------------------------------------------------

def test_kmp_finds_match():
    matches = kmp_search("fire", "massive fire breaking out")
    assert len(matches) == 1
    assert matches[0] == 8


def test_kmp_case_insensitive():
    matches = kmp_search("FIRE", "massive fire breaking out")
    assert len(matches) == 1


def test_kmp_no_match():
    matches = kmp_search("flood", "massive fire breaking out")
    assert matches == []


def test_kmp_multiple_matches():
    # KMP counts overlapping matches: "aa" in "aaaa" → starts at 0, 1, 2
    matches = kmp_search("aa", "aaaa")
    assert len(matches) == 3


def test_kmp_empty_pattern():
    assert kmp_search("", "some text") == []


# ---------------------------------------------------------------------------
# Sorting
# ---------------------------------------------------------------------------

def test_merge_sort_priority_desc(sample_incidents):
    sorted_incs = merge_sort_incidents(sample_incidents, key="priority", reverse=True)
    priorities = [i.priority for i in sorted_incs]
    assert priorities == sorted(priorities, reverse=True)


def test_merge_sort_priority_asc(sample_incidents):
    sorted_incs = merge_sort_incidents(sample_incidents, key="priority", reverse=False)
    priorities = [i.priority for i in sorted_incs]
    assert priorities == sorted(priorities)


def test_merge_sort_preserves_all(sample_incidents):
    sorted_incs = merge_sort_incidents(sample_incidents, key="priority", reverse=True)
    assert len(sorted_incs) == len(sample_incidents)


# ---------------------------------------------------------------------------
# Inverted Index
# ---------------------------------------------------------------------------

def test_inverted_index_basic(sample_incidents):
    index = InvertedIndex()
    index.build_index(sample_incidents)
    results = index.search("fire")
    ids = {inc.id for inc in results}
    assert "INC001" in ids  # "Fire" type and "fire" in description


def test_inverted_index_no_results(sample_incidents):
    index = InvertedIndex()
    index.build_index(sample_incidents)
    results = index.search("tornado")
    assert results == []


def test_inverted_index_multi_token(sample_incidents):
    index = InvertedIndex()
    index.build_index(sample_incidents)
    # Both "chemical" and "spill" are in INC004
    results = index.search("chemical spill")
    ids = {inc.id for inc in results}
    assert "INC004" in ids


# ---------------------------------------------------------------------------
# ML / NLP
# ---------------------------------------------------------------------------

def test_nlp_priority_range():
    for desc in [
        "massive fire spreading rapidly",
        "cat stuck in tree",
        "chemical spill hazardous material",
        "minor fender bender no injuries",
    ]:
        priority = predict_priority_nlp(desc)
        assert 1 <= priority <= 5, f"Priority {priority} out of range for: {desc}"


def test_nlp_high_severity():
    priority = predict_priority_nlp("huge fire spreading rapidly multiple houses burning")
    assert priority >= 4


def test_nlp_low_severity():
    priority = predict_priority_nlp("cat stuck in tree")
    assert priority <= 2


def test_nlp_priority_handles_empty_and_whitespace():
    assert predict_priority_nlp("") == 2
    assert predict_priority_nlp("   \n\t  ") == 2


def test_nlp_priority_normalizes_case_and_spacing():
    noisy = "  HUGE   FIRE   spreading rapidly   "
    clean = "huge fire spreading rapidly"
    assert predict_priority_nlp(noisy) == predict_priority_nlp(clean)


def test_predictive_prepositioning_recommends_hotspot_moves():
    incidents = [
        Incident("INC_A", "Fire", "Downtown", 0, 1, 4),
        Incident("INC_B", "Fire", "Downtown", 1, 1, 4),
        Incident("INC_C", "Medical", "Midtown", 2, 1, 3),
    ]
    resources = [
        Resource("R1", "Ambulance", "Uptown"),
    ]

    recs = predictive_prepositioning(incidents, resources)
    assert len(recs) == 1
    assert recs[0]["Recommended Deployment"] == "Downtown"


# ---------------------------------------------------------------------------
# Pydantic Validation
# ---------------------------------------------------------------------------

def test_incident_invalid_priority():
    with pytest.raises(Exception):
        Incident("X", "Fire", "Zone", 0, 1, 6)  # priority > 5


def test_incident_zero_duration():
    with pytest.raises(Exception):
        Incident("X", "Fire", "Zone", 0, 0, 3)  # duration == 0


def test_incident_negative_start():
    with pytest.raises(Exception):
        Incident("X", "Fire", "Zone", -1, 1, 3)  # start_time < 0


def test_incident_empty_zone():
    with pytest.raises(Exception):
        Incident("X", "Fire", "   ", 0, 1, 3)  # empty zone

