from __future__ import annotations

from statistics import mean
from typing import Any

from .algorithms import solve_path
from .models import Coord
from .world import VoxelWorld


def run_benchmark(
    cases: int,
    width: int,
    height: int,
    depth: int,
    obstacle_ratio: float,
    algorithms: list[str],
    diagonal: bool,
    seed: int,
) -> dict[str, Any]:
    start: Coord = (0, 0, 0)
    goal: Coord = (width - 1, height - 1, depth - 1)
    rows: list[dict[str, Any]] = []

    for case_index in range(cases):
        case_seed = seed + case_index
        world = VoxelWorld.random(
            width,
            height,
            depth,
            obstacle_ratio,
            seed=case_seed,
            protected=(start, goal),
        )
        for algorithm in algorithms:
            result = solve_path(
                world,
                start,
                goal,
                algorithm=algorithm,
                diagonal=diagonal,
                seed=case_seed,
            )
            rows.append(
                {
                    "case": case_index,
                    "seed": case_seed,
                    "algorithm": result.algorithm,
                    "found": result.found,
                    "distance": result.distance,
                    "elapsed_ms": result.elapsed_ms,
                    "visited_nodes": result.visited_nodes,
                    "path_nodes": len(result.path),
                }
            )

    return {
        "config": {
            "cases": cases,
            "width": width,
            "height": height,
            "depth": depth,
            "obstacle_ratio": obstacle_ratio,
            "algorithms": algorithms,
            "diagonal": diagonal,
            "seed": seed,
        },
        "summary": _summarize(rows),
        "rows": rows,
    }


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    algorithms = sorted({row["algorithm"] for row in rows})
    for algorithm in algorithms:
        subset = [row for row in rows if row["algorithm"] == algorithm]
        solved = [row for row in subset if row["found"]]
        summary[algorithm] = {
            "success_rate": round(len(solved) / len(subset), 3) if subset else 0.0,
            "avg_elapsed_ms": round(mean(row["elapsed_ms"] for row in subset), 4) if subset else 0.0,
            "avg_visited_nodes": round(mean(row["visited_nodes"] for row in subset), 2) if subset else 0.0,
            "avg_distance_when_found": round(mean(row["distance"] for row in solved), 4) if solved else 0.0,
        }
    return summary

