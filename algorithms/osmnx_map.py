import osmnx as ox
import networkx as nx
import folium


def segment_travel_time_seconds(G, u, v):
    edge_data = G.get_edge_data(u, v)
    if edge_data is None:
        return 0.0

    # Simple graph edge attributes: {'travel_time': ...}
    if "travel_time" in edge_data:
        return float(edge_data.get("travel_time", 0.0))

    # MultiDiGraph edge bundle: {key: {'travel_time': ...}, ...}
    best_time = float("inf")
    for attrs in edge_data.values():
        if isinstance(attrs, dict) and attrs.get("travel_time") is not None:
            best_time = min(best_time, float(attrs["travel_time"]))

    if best_time != float("inf"):
        return best_time
    return 0.0

def get_real_street_graph(place_name="Piedmont, California, USA"):
    # Fetch street network for a small city to avoid long load times
    # We use a smaller city so the app remains fast.
    G = ox.graph_from_place(place_name, network_type='drive')
    G = ox.add_edge_speeds(G)
    G = ox.add_edge_travel_times(G)
    return G

def route_on_real_map(G, orig_node, dest_node):
    # Shortest path by travel time.
    try:
        route = nx.shortest_path(G, orig_node, dest_node, weight='travel_time')
    except nx.NodeNotFound as exc:
        raise ValueError("Selected node does not exist in the downloaded street graph.") from exc
    except nx.NetworkXNoPath as exc:
        raise ValueError("No drivable route exists between the selected intersections.") from exc
    
    # Get coordinates for the route
    route_coords = []
    for node in route:
        route_coords.append((G.nodes[node]['y'], G.nodes[node]['x']))

    if not route_coords:
        raise ValueError("Route could not be resolved into map coordinates.")

    travel_time_seconds = 0.0
    for u, v in zip(route[:-1], route[1:]):
        travel_time_seconds += segment_travel_time_seconds(G, u, v)
        
    # Create map centered on origin
    m = folium.Map(location=route_coords[0], zoom_start=15, tiles="cartodbdark_matter")
    
    # Draw route
    folium.PolyLine(route_coords, color="#00ff9d", weight=5, opacity=0.8).add_to(m)
    
    # Add markers
    folium.Marker(route_coords[0], tooltip="Dispatch Origin", icon=folium.Icon(color="blue", icon="info-sign")).add_to(m)
    folium.Marker(route_coords[-1], tooltip="Emergency Scene", icon=folium.Icon(color="red", icon="fire")).add_to(m)
    
    return m, travel_time_seconds / 60.0  # Return time in minutes
