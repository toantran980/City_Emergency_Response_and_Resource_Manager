from models import CityMap, Incident, Resource
import urllib.request
import json
import random
from typing import List, Tuple


def create_sample_city() -> CityMap:
    city = CityMap()
    edges = [
        ("Downtown", "North Hills", 10),
        ("Downtown", "South Side", 8),
        ("Downtown", "East End", 12),
        ("Downtown", "West End", 15),
        ("North Hills", "West End", 20),
        ("North Hills", "Uptown", 5),
        ("South Side", "East End", 10),
        ("South Side", "Industrial Park", 18),
        ("East End", "Airport", 25),
        ("Uptown", "Airport", 30),
        ("Industrial Park", "West End", 22),
        ("Airport", "Industrial Park", 35)
    ]
    for u, v, w in edges:
        city.add_edge(u, v, w)
        
    # Assign random coordinates for A* heuristic
    for node in city.nodes:
        city.set_location(node, random.uniform(0, 100), random.uniform(0, 100))
        
    return city

def create_sample_incidents() -> List[Incident]:
    incidents = [
        Incident("INC001", "Fire", "North Hills", 0, 3, 5, "Major structural fire at residential complex."),
        Incident("INC002", "Medical", "Downtown", 1, 1, 4, "Heart attack reported at central station."),
        Incident("INC003", "Traffic", "Airport", 2, 2, 2, "Minor fender bender causing traffic backup."),
        Incident("INC004", "Hazmat", "Industrial Park", 0, 5, 5, "Chemical spill detected, requires immediate containment."),
        Incident("INC005", "Rescue", "West End", 3, 4, 3, "Person trapped in elevator during power outage."),
        Incident("INC006", "Medical", "South Side", 5, 2, 4, "Multiple injury collision on main highway."),
        Incident("INC007", "Fire", "East End", 4, 3, 3, "Brush fire spreading towards residential area."),
        Incident("INC008", "Police", "Uptown", 2, 1, 2, "Report of suspicious activity in commercial building.")
    ]
    return incidents

def create_sample_resources() -> List[Resource]:
    return [
        Resource("RES001", "Fire Truck", "Downtown"),
        Resource("RES002", "Ambulance", "South Side"),
        Resource("RES003", "Hazmat Team", "Industrial Park"),
        Resource("RES004", "Police Cruiser", "Uptown")
    ]

def fetch_real_data() -> Tuple[CityMap, List[Incident], List[Resource]]:
    """Fetches live emergency alerts from NWS and dynamically builds a map from real counties."""
    incidents = []
    city = CityMap()
    real_zones = set()
    
    try:
        url = "https://api.weather.gov/alerts/active?area=CA"
        req = urllib.request.Request(url, headers={'User-Agent': 'CityEmergencyApp/1.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            
        features = data.get('features', [])[:12] # Limit to 12 for a good map size
        
        for idx, feature in enumerate(features):
            props = feature['properties']
            
            inc_id = f"NWS{idx:03d}"
            type_name = props.get('event', 'Unknown Alert').replace(' Warning', '').replace(' Watch', '').strip() or 'Alert'

            severity = props.get('severity', 'Minor')
            severity_map = {'Extreme': 5, 'Severe': 4, 'Moderate': 3, 'Minor': 2, 'Unknown': 1}
            raw_priority = severity_map.get(severity, 2)
            # Clamp to valid Pydantic range
            priority = max(1, min(5, raw_priority))

            desc = props.get('headline', '')
            if not desc:
                desc = props.get('description', 'No description available.')
            desc = (desc.replace('\n', ' ').strip() or 'No description available.')

            # Extract real location (first item before semicolon)
            raw_area = props.get('areaDesc', 'Unknown Region').split(';')[0].strip()
            # Clean up long names for the map
            zone = raw_area.replace(' County', '').replace(' Mountains', '').replace(' Beaches', '').replace(' Valleys', '')[:15].strip()
            if not zone:
                zone = f"Zone{idx}"
            real_zones.add(zone)

            start_time = float(random.randint(0, 10))
            duration = float(random.randint(1, 6))
            
            incidents.append(Incident(inc_id, type_name, zone, start_time, duration, priority, desc))
            
    except Exception as e:
        print(f"API Error: {e}")
        return create_sample_city(), create_sample_incidents(), create_sample_resources()
        
    if not incidents:
        return create_sample_city(), create_sample_incidents(), create_sample_resources()
        
    # Build a real connected graph out of the discovered zones
    zones_list = list(real_zones)
    # Ensure it's connected
    for i in range(len(zones_list) - 1):
        city.add_edge(zones_list[i], zones_list[i+1], random.randint(10, 45))
    
    # Add random cross-edges for realism
    for _ in range(len(zones_list)):
        u = random.choice(zones_list)
        v = random.choice(zones_list)
        if u != v:
            city.add_edge(u, v, random.randint(15, 60))
            
    # Assign random coordinates for A* heuristic
    for node in zones_list:
        city.set_location(node, random.uniform(0, 100), random.uniform(0, 100))
            
    # Create resources in these real zones
    resources = [
        Resource("RES001", "Fire Engine", random.choice(zones_list)),
        Resource("RES002", "Paramedic", random.choice(zones_list)),
        Resource("RES003", "Hazmat Team", random.choice(zones_list)),
        Resource("RES004", "Highway Patrol", random.choice(zones_list))
    ]
        
    return city, incidents, resources
