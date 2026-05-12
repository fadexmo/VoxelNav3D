from __future__ import annotations

from dataclasses import dataclass, field
from math import sqrt
from typing import Any

Coord = tuple[int, int, int]


def euclidean(a: Coord, b: Coord) -> float:
    return sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def squared_distance(a: Coord, b: Coord) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def path_length(path: tuple[Coord, ...] | list[Coord]) -> float:
    if len(path) < 2:
        return 0.0
    return sum(euclidean(path[index - 1], path[index]) for index in range(1, len(path)))


@dataclass(frozen=True)
class PathResult:
    algorithm: str
    found: bool
    path: tuple[Coord, ...]
    visited_nodes: int
    elapsed_ms: float
    distance: float
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "found": self.found,
            "path": [list(point) for point in self.path],
            "visited_nodes": self.visited_nodes,
            "elapsed_ms": round(self.elapsed_ms, 4),
            "distance": round(self.distance, 4),
            "metadata": self.metadata,
        }

