from __future__ import annotations

from ..models import Coord, PathResult
from ..world import VoxelWorld
from .grid import astar, dijkstra
from .rrt_star import rrt_star

AVAILABLE_ALGORITHMS = ("astar", "dijkstra", "rrt-star")


def solve_path(
    world: VoxelWorld,
    start: Coord,
    goal: Coord,
    algorithm: str = "astar",
    diagonal: bool = False,
    seed: int | None = None,
) -> PathResult:
    normalized = algorithm.lower()
    if normalized == "astar":
        return astar(world, start, goal, diagonal=diagonal)
    if normalized == "dijkstra":
        return dijkstra(world, start, goal, diagonal=diagonal)
    if normalized in {"rrt", "rrt-star", "rrt_star"}:
        return rrt_star(world, start, goal, seed=seed)
    raise ValueError(f"Unknown algorithm {algorithm!r}. Expected one of: {', '.join(AVAILABLE_ALGORITHMS)}")

