from typing import List, Tuple
from models import CityMap


def kruskal(city_map: CityMap) -> Tuple[List[Tuple[str, str, float]], float]:
    """Return the MST edges and total cost using Kruskal's algorithm."""
    edges = []
    for u in city_map.graph:
        for v, weight in city_map.graph[u].items():
            if u < v: # Avoid duplicates
                edges.append((weight, u, v))
                
    edges.sort()
    
    parent = {node: node for node in city_map.nodes}
    def find(i):
        if parent[i] == i:
            return i
        parent[i] = find(parent[i])
        return parent[i]
        
    def union(i, j):
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            parent[root_i] = root_j
            return True
        return False
        
    mst = []
    total_cost = 0
    for weight, u, v in edges:
        if union(u, v):
            mst.append((u, v, weight))
            total_cost += weight
            
    return mst, total_cost
