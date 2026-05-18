from decimal import Decimal, ROUND_HALF_UP
from typing import List, Tuple
from models import Incident


def activity_selection(incidents: List[Incident]) -> List[Incident]:
    """Return the maximum set of non-overlapping incidents sorted by end time."""
    sorted_incidents = sorted(incidents, key=lambda x: (x.end_time, x.start_time))
    
    selected = []
    last_end_time = float("-inf")
    
    for incident in sorted_incidents:
        if incident.start_time >= last_end_time:
            selected.append(incident)
            last_end_time = incident.end_time
            
    return selected


def _to_scaled_int(value: float, scale: int) -> int:
    """Convert a float time value to integer units using deterministic rounding."""
    return int((Decimal(str(value)) * scale).to_integral_value(rounding=ROUND_HALF_UP))


def _time_scale(incidents: List[Incident], max_hours: float) -> int:
    """Choose a safe DP time scale from decimal precision, capped at 2 decimals."""
    max_decimals = 0
    for val in [max_hours, *[inc.duration for inc in incidents]]:
        exponent = Decimal(str(val)).as_tuple().exponent
        if exponent < 0:
            max_decimals = max(max_decimals, -exponent)
    max_decimals = min(max_decimals, 2)
    return 10 ** max_decimals


def knapsack_scheduling(incidents: List[Incident], max_hours: float) -> Tuple[List[Incident], int]:
    """Return incidents maximising total priority within max_hours using 0/1 Knapsack.

    Supports fractional durations via time discretization (up to 2 decimal places).
    """
    if max_hours < 0:
        raise ValueError("max_hours must be >= 0")
    if max_hours == 0 or not incidents:
        return [], 0

    scale = _time_scale(incidents, max_hours)
    capacity = _to_scaled_int(max_hours, scale)

    weights = [_to_scaled_int(inc.duration, scale) for inc in incidents]

    n = len(incidents)
    dp = [[0 for _ in range(capacity + 1)] for _ in range(n + 1)]
    
    for i in range(1, n + 1):
        inc = incidents[i - 1]
        weight = weights[i - 1]
        val = inc.priority
        for w in range(1, capacity + 1):
            if weight <= w:
                dp[i][w] = max(val + dp[i - 1][w - weight], dp[i - 1][w])
            else:
                dp[i][w] = dp[i - 1][w]
                
    # Backtrack to find selected items
    res = dp[n][capacity]
    w = capacity
    selected = []
    for i in range(n, 0, -1):
        if res <= 0:
            break
        if res == dp[i - 1][w]:
            continue
        selected.append(incidents[i - 1])
        res -= incidents[i - 1].priority
        w -= weights[i - 1]

    selected.reverse()
            
    return selected, dp[n][capacity]
