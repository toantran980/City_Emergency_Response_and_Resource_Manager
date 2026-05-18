from typing import List
from models import Incident


def merge_sort_incidents(incidents: List[Incident], key: str = 'priority', reverse: bool = True) -> List[Incident]:
    """Recursively sort incidents by the given attribute key using merge sort."""
    if len(incidents) <= 1:
        return incidents
        
    mid = len(incidents) // 2
    left = merge_sort_incidents(incidents[:mid], key, reverse)
    right = merge_sort_incidents(incidents[mid:], key, reverse)
    
    return merge(left, right, key, reverse)
    
def merge(left: List[Incident], right: List[Incident], key: str, reverse: bool) -> List[Incident]:
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        val_l = getattr(left[i], key)
        val_r = getattr(right[j], key)
        
        condition = val_l >= val_r if reverse else val_l <= val_r
        
        if condition:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
            
    result.extend(left[i:])
    result.extend(right[j:])
    return result
