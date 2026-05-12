from __future__ import annotations

from math import sqrt
from random import Random
from time import perf_counter

from ..models import Coord, PathResult, euclidean, path_length, squared_distance
from ..world import VoxelWorld
from .grid import _validate_query


def rrt_star(
    world: VoxelWorld,
    start: Coord,
    goal: Coord,
    iterations: int = 2500,
    step_size: int = 3,
    rewire_radius: int = 5,
    goal_bias: float = 0.12,
    seed: int | None = None,
) -> PathResult:
    _validate_query(world, start, goal)
    if iterations <= 0:
        raise ValueError("iterations must be positive")
    if step_size <= 0:
        raise ValueError("step_size must be positive")

    started_at = perf_counter()
    rng = Random(seed)
    nodes: list[Coord] = [start]
    node_set: set[Coord] = {start}
    parent: dict[Coord, Coord] = {}
    cost: dict[Coord, float] = {start: 0.0}

    best_goal: Coord | None = start if start == goal else None

    for _ in range(iterations):
        sample = goal if rng.random() < goal_bias else _sample_free(world, rng)
        nearest = min(nodes, key=lambda node: squared_distance(node, sample))
        candidate = _steer(nearest, sample, step_size)

        if candidate in node_set or not world.is_free(candidate):
            continue
        if not world.is_line_free(nearest, candidate):
            continue

        near_nodes = [
            node
            for node in nodes
            if squared_distance(node, candidate) <= rewire_radius * rewire_radius
            and world.is_line_free(node, candidate)
        ]
        chosen_parent = nearest
        chosen_cost = cost[nearest] + euclidean(nearest, candidate)
        for node in near_nodes:
            possible_cost = cost[node] + euclidean(node, candidate)
            if possible_cost < chosen_cost:
                chosen_parent = node
                chosen_cost = possible_cost

        nodes.append(candidate)
        node_set.add(candidate)
        parent[candidate] = chosen_parent
        cost[candidate] = chosen_cost

        for node in near_nodes:
            if node == chosen_parent or node == start:
                continue
            possible_cost = chosen_cost + euclidean(candidate, node)
            if possible_cost < cost[node]:
                parent[node] = candidate
                cost[node] = possible_cost

        if squared_distance(candidate, goal) <= step_size * step_size and world.is_line_free(candidate, goal):
            goal_cost = cost[candidate] + euclidean(candidate, goal)
            if best_goal is None or goal_cost < cost.get(goal, float("inf")):
                parent[goal] = candidate
                cost[goal] = goal_cost
                best_goal = goal
                if goal not in node_set:
                    nodes.append(goal)
                    node_set.add(goal)

    elapsed_ms = (perf_counter() - started_at) * 1000
    if best_goal is None:
        return PathResult(
            algorithm="rrt-star",
            found=False,
            path=(),
            visited_nodes=len(nodes),
            elapsed_ms=elapsed_ms,
            distance=0.0,
            metadata={
                "iterations": iterations,
                "step_size": step_size,
                "rewire_radius": rewire_radius,
                "goal_bias": goal_bias,
            },
        )

    path = _reconstruct(parent, start, best_goal)
    return PathResult(
        algorithm="rrt-star",
        found=True,
        path=path,
        visited_nodes=len(nodes),
        elapsed_ms=elapsed_ms,
        distance=path_length(path),
        metadata={
            "iterations": iterations,
            "step_size": step_size,
            "rewire_radius": rewire_radius,
            "goal_bias": goal_bias,
        },
    )


def _sample_free(world: VoxelWorld, rng: Random) -> Coord:
    while True:
        cell = (
            rng.randrange(world.width),
            rng.randrange(world.height),
            rng.randrange(world.depth),
        )
        if world.is_free(cell):
            return cell


def _steer(source: Coord, target: Coord, step_size: int) -> Coord:
    dx = target[0] - source[0]
    dy = target[1] - source[1]
    dz = target[2] - source[2]
    distance = sqrt(dx * dx + dy * dy + dz * dz)
    if distance <= step_size:
        return target
    scale = step_size / distance
    return (
        round(source[0] + dx * scale),
        round(source[1] + dy * scale),
        round(source[2] + dz * scale),
    )


def _reconstruct(parent: dict[Coord, Coord], start: Coord, goal: Coord) -> tuple[Coord, ...]:
    current = goal
    path = [current]
    while current != start:
        current = parent[current]
        path.append(current)
    path.reverse()
    return tuple(path)

