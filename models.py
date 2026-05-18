from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Set, Tuple

class Incident(BaseModel):
    id: str = Field(alias="inc_id")
    type: str = Field(alias="type_name")
    zone: str
    start_time: float
    duration: float
    priority: int
    description: str = ""
    assigned_resource: Optional[str] = None

    @field_validator("priority")
    @classmethod
    def priority_must_be_1_to_5(cls, v: int) -> int:
        if not 1 <= v <= 5:
            raise ValueError(f"priority must be between 1 and 5, got {v}")
        return v

    @field_validator("duration")
    @classmethod
    def duration_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError(f"duration must be > 0, got {v}")
        return v

    @field_validator("start_time")
    @classmethod
    def start_time_must_be_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError(f"start_time must be >= 0, got {v}")
        return v

    @field_validator("zone", "type", mode="before")
    @classmethod
    def string_must_not_be_empty(cls, v: str) -> str:
        if not str(v).strip():
            raise ValueError("Field must not be an empty string")
        return str(v).strip()

    @property
    def end_time(self) -> float:
        return self.start_time + self.duration

    def __init__(self, inc_id: str, type_name: str, zone: str, start_time: float, duration: float, priority: int, description: str = "", **kwargs):
        super().__init__(inc_id=inc_id, type_name=type_name, zone=zone, start_time=start_time, duration=duration, priority=priority, description=description, **kwargs)

    def __repr__(self) -> str:
        return f"Incident({self.id}, {self.type}, Zone: {self.zone}, Prio: {self.priority})"

class Resource(BaseModel):
    id: str = Field(alias="res_id")
    type: str = Field(alias="type_name")
    current_zone: str

    @field_validator("current_zone", "type", mode="before")
    @classmethod
    def string_must_not_be_empty(cls, v: str) -> str:
        if not str(v).strip():
            raise ValueError("Field must not be an empty string")
        return str(v).strip()

    def __init__(self, res_id: str, type_name: str, current_zone: str, **kwargs):
        super().__init__(res_id=res_id, type_name=type_name, current_zone=current_zone, **kwargs)

class CityMap:
    def __init__(self) -> None:
        self.graph: Dict[str, Dict[str, float]] = {}  # adj list: node -> {neighbor: weight}
        self.nodes: Set[str] = set()
        self.locations: Dict[str, Tuple[float, float]] = {}  # node -> (x, y) coordinates for A* heuristic

    def add_edge(self, u: str, v: str, weight: float) -> None:
        self.nodes.add(u)
        self.nodes.add(v)
        if u not in self.graph: self.graph[u] = {}
        if v not in self.graph: self.graph[v] = {}
        self.graph[u][v] = weight
        self.graph[v][u] = weight  # Undirected

    def set_location(self, node: str, x: float, y: float) -> None:
        self.locations[node] = (x, y)

