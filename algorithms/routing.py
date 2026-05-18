import heapq
import math
from typing import Dict, Tuple, List, Optional, Any
from models import CityMap

def dijkstra(city_map: CityMap, start: str, end: Optional[str] = None) -> Tuple[Any, Any]:
    distances: Dict[str, float] = {node: float('inf') for node in city_map.nodes}
    distances[start] = 0
    pq: List[Tuple[float, str]] = [(0.0, start)]
    previous: Dict[str, Optional[str]] = {node: None for node in city_map.nodes}
    
    while pq:
        current_dist, current_node = heapq.heappop(pq)
        
        if current_dist > distances[current_node]:
            continue
            
        if end and current_node == end:
            break
            
        for neighbor, weight in city_map.graph.get(current_node, {}).items():
            distance = current_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous[neighbor] = current_node
                heapq.heappush(pq, (distance, neighbor))
                
    if end:
        path: List[str] = []
        curr = end
        while curr is not None:
            path.insert(0, curr)
            curr = previous[curr]
        if distances[end] == float('inf'):
            return [], float('inf')
        return path, distances[end]
        
    return distances, previous

def heuristic(city_map: CityMap, u: str, v: str) -> float:
    if u not in city_map.locations or v not in city_map.locations:
        return 0.0
    x1, y1 = city_map.locations[u]
    x2, y2 = city_map.locations[v]
    return math.sqrt((x1-x2)**2 + (y1-y2)**2)

def a_star_search(city_map: CityMap, start: str, end: str) -> Tuple[List[str], float]:
    if start not in city_map.nodes or end not in city_map.nodes:
        return [], float('inf')
        
    g_score: Dict[str, float] = {node: float('inf') for node in city_map.nodes}
    g_score[start] = 0
    f_score: Dict[str, float] = {node: float('inf') for node in city_map.nodes}
    f_score[start] = heuristic(city_map, start, end)
    
    pq: List[Tuple[float, str]] = [(f_score[start], start)]
    previous: Dict[str, Optional[str]] = {node: None for node in city_map.nodes}
    
    while pq:
        current_f, current_node = heapq.heappop(pq)

        # Skip outdated queue entries that no longer match the best known score.
        if current_f > f_score[current_node]:
            continue
        
        if current_node == end:
            path: List[str] = []
            curr = end
            while curr is not None:
                path.insert(0, curr)
                curr = previous[curr]
            return path, g_score[end]
            
        for neighbor, weight in city_map.graph.get(current_node, {}).items():
            tentative_g_score = g_score[current_node] + weight
            if tentative_g_score < g_score[neighbor]:
                previous[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = g_score[neighbor] + heuristic(city_map, neighbor, end)
                heapq.heappush(pq, (f_score[neighbor], neighbor))
                    
    return [], float('inf')
