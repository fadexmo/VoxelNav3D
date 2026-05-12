from __future__ import annotations

from heapq import heappop, heappush
from itertools import count
from time import perf_counter

from ..models import Coord, PathResult, euclidean, path_length
from ..world import VoxelWorld


def dijkstra(world: VoxelWorld, start: Coord, goal: Coord, diagonal: bool = False) -> PathResult:
    return _graph_search(world, start, goal, diagonal=diagonal, heuristic_weight=0.0, name="dijkstra")


def astar(
    world: VoxelWorld,
    start: Coord,
    goal: Coord,
    diagonal: bool = False,
    heuristic_weight: float = 1.0,
) -> PathResult:
    return _graph_search(
        world,
        start,
        goal,
        diagonal=diagonal,
        heuristic_weight=heuristic_weight,
        name="astar",
    )


def _graph_search(
    world: VoxelWorld,
    start: Coord,
    goal: Coord,
    diagonal: bool,
    heuristic_weight: float,
    name: str,
) -> PathResult:
    _validate_query(world, start, goal)
    started_at = perf_counter()
    tie_breaker = count()
    frontier: list[tuple[float, int, Coord]] = []
    heappush(frontier, (0.0, next(tie_breaker), start))

    came_from: dict[Coord, Coord] = {}
    cost_so_far: dict[Coord, float] = {start: 0.0}
    closed: set[Coord] = set()

    while frontier:
        _, _, current = heappop(frontier)
        if current in closed:
            continue
        closed.add(current)

        if current == goal:
            path = _reconstruct(came_from, start, goal)
            elapsed_ms = (perf_counter() - started_at) * 1000
            return PathResult(
                algorithm=name,
                found=True,
                path=path,
                visited_nodes=len(closed),
                elapsed_ms=elapsed_ms,
                distance=path_length(path),
                metadata={"diagonal": diagonal, "frontier_remaining": len(frontier)},
            )

        for neighbor in world.neighbors(current, diagonal=diagonal):
            new_cost = cost_so_far[current] + euclidean(current, neighbor)
            if new_cost < cost_so_far.get(neighbor, float("inf")):
                cost_so_far[neighbor] = new_cost
                priority = new_cost + heuristic_weight * euclidean(neighbor, goal)
                came_from[neighbor] = current
                heappush(frontier, (priority, next(tie_breaker), neighbor))

    elapsed_ms = (perf_counter() - started_at) * 1000
    return PathResult(
        algorithm=name,
        found=False,
        path=(),
        visited_nodes=len(closed),
        elapsed_ms=elapsed_ms,
        distance=0.0,
        metadata={"diagonal": diagonal},
    )


def _validate_query(world: VoxelWorld, start: Coord, goal: Coord) -> None:
    if not world.is_free(start):
        raise ValueError(f"Start is blocked or outside world: {start}")
    if not world.is_free(goal):
        raise ValueError(f"Goal is blocked or outside world: {goal}")


def _reconstruct(came_from: dict[Coord, Coord], start: Coord, goal: Coord) -> tuple[Coord, ...]:
    current = goal
    path = [current]
    while current != start:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return tuple(path)

