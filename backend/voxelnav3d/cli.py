from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .algorithms import AVAILABLE_ALGORITHMS, solve_path
from .api import run_server
from .benchmark import run_benchmark
from .serialization import load_world, save_world, write_json
from .world import VoxelWorld, parse_coord


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="voxelnav",
        description="3D voxel path planning engine for drone and robot navigation.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    generate = subcommands.add_parser("generate", help="Generate a random voxel map")
    _add_world_args(generate)
    generate.add_argument("--output", "-o", default="examples/maps/generated.json")
    generate.set_defaults(func=_generate)

    solve = subcommands.add_parser("solve", help="Solve a path planning query")
    solve.add_argument("--map", "-m", required=True, help="Path to a voxel map JSON file")
    solve.add_argument("--algo", choices=AVAILABLE_ALGORITHMS, default="astar")
    solve.add_argument("--start", default="0,0,0")
    solve.add_argument("--goal", default=None, help="Defaults to the opposite world corner")
    solve.add_argument("--diagonal", action="store_true", help="Allow 26-neighbor grid movement")
    solve.add_argument("--seed", type=int, default=7)
    solve.add_argument("--output", "-o", default=None, help="Optional result JSON path")
    solve.set_defaults(func=_solve)

    benchmark = subcommands.add_parser("benchmark", help="Run repeatable benchmark cases")
    _add_world_args(benchmark)
    benchmark.add_argument("--cases", type=int, default=10)
    benchmark.add_argument("--algos", default="astar,dijkstra,rrt-star")
    benchmark.add_argument("--diagonal", action="store_true")
    benchmark.add_argument("--output", "-o", default="examples/results/benchmark.json")
    benchmark.set_defaults(func=_benchmark)

    serve = subcommands.add_parser("serve", help="Run the API and static viewer")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument("--viewer-dir", default="viewer")
    serve.set_defaults(func=_serve)

    return parser


def _add_world_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--width", type=int, default=28)
    parser.add_argument("--height", type=int, default=18)
    parser.add_argument("--depth", type=int, default=10)
    parser.add_argument("--obstacle-ratio", type=float, default=0.16)
    parser.add_argument("--seed", type=int, default=7)


def _generate(args: argparse.Namespace) -> int:
    start = (0, 0, 0)
    goal = (args.width - 1, args.height - 1, args.depth - 1)
    world = VoxelWorld.random(
        args.width,
        args.height,
        args.depth,
        args.obstacle_ratio,
        seed=args.seed,
        protected=(start, goal),
    )
    save_world(args.output, world)
    print(f"Generated {args.output}: {world.width}x{world.height}x{world.depth}, obstacles={len(world.obstacles)}")
    return 0


def _solve(args: argparse.Namespace) -> int:
    world = load_world(args.map)
    start = parse_coord(args.start)
    goal = parse_coord(args.goal) if args.goal else (world.width - 1, world.height - 1, world.depth - 1)
    result = solve_path(
        world,
        start,
        goal,
        algorithm=args.algo,
        diagonal=args.diagonal,
        seed=args.seed,
    )
    payload = {"world": _world_summary(world), "query": _query(args.algo, start, goal, args.diagonal), "result": result.to_dict()}
    if args.output:
        write_json(args.output, payload)
    print(_format_result(payload))
    return 0 if result.found else 2


def _benchmark(args: argparse.Namespace) -> int:
    algorithms = [name.strip() for name in args.algos.split(",") if name.strip()]
    payload = run_benchmark(
        cases=args.cases,
        width=args.width,
        height=args.height,
        depth=args.depth,
        obstacle_ratio=args.obstacle_ratio,
        algorithms=algorithms,
        diagonal=args.diagonal,
        seed=args.seed,
    )
    write_json(args.output, payload)
    print(f"Wrote benchmark results to {args.output}")
    for algorithm, row in payload["summary"].items():
        print(
            f"{algorithm:9} success={row['success_rate']:.3f} "
            f"avg_ms={row['avg_elapsed_ms']:.3f} "
            f"avg_visited={row['avg_visited_nodes']:.1f} "
            f"avg_dist={row['avg_distance_when_found']:.2f}"
        )
    return 0


def _serve(args: argparse.Namespace) -> int:
    viewer_dir = Path(args.viewer_dir).resolve()
    print(f"Serving VoxelNav3D at http://{args.host}:{args.port}")
    run_server(args.host, args.port, viewer_dir)
    return 0


def _world_summary(world: VoxelWorld) -> dict[str, Any]:
    return {
        "width": world.width,
        "height": world.height,
        "depth": world.depth,
        "obstacles": len(world.obstacles),
        "free_cells": world.free_cells,
    }


def _query(algorithm: str, start: tuple[int, int, int], goal: tuple[int, int, int], diagonal: bool) -> dict[str, Any]:
    return {
        "algorithm": algorithm,
        "start": list(start),
        "goal": list(goal),
        "diagonal": diagonal,
    }


def _format_result(payload: dict[str, Any]) -> str:
    result = payload["result"]
    return json.dumps(
        {
            "found": result["found"],
            "algorithm": result["algorithm"],
            "distance": result["distance"],
            "elapsed_ms": result["elapsed_ms"],
            "visited_nodes": result["visited_nodes"],
            "path_nodes": len(result["path"]),
        },
        indent=2,
    )

