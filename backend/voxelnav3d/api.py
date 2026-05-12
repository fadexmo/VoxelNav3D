from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from .algorithms import solve_path
from .benchmark import run_benchmark
from .world import VoxelWorld, parse_coord


def run_server(host: str, port: int, viewer_dir: Path) -> None:
    handler = _handler_factory(viewer_dir)
    server = ThreadingHTTPServer((host, port), handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _handler_factory(viewer_dir: Path) -> type[BaseHTTPRequestHandler]:
    root = viewer_dir.resolve()

    class VoxelNavHandler(BaseHTTPRequestHandler):
        server_version = "VoxelNav3D/0.1"

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/health":
                self._send_json({"status": "ok"})
                return
            self._serve_static(parsed.path, root)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            try:
                payload = self._read_json()
                if parsed.path == "/api/generate":
                    self._send_json(_generate(payload))
                    return
                if parsed.path == "/api/solve":
                    self._send_json(_solve(payload))
                    return
                if parsed.path == "/api/benchmark":
                    self._send_json(_benchmark(payload))
                    return
                self._send_error(HTTPStatus.NOT_FOUND, f"Unknown endpoint: {parsed.path}")
            except ValueError as error:
                self._send_error(HTTPStatus.BAD_REQUEST, str(error))
            except Exception as error:  # pragma: no cover - keeps local API debuggable.
                self._send_error(HTTPStatus.INTERNAL_SERVER_ERROR, repr(error))

        def log_message(self, format: str, *args: Any) -> None:
            print(f"{self.address_string()} - {format % args}")

        def _read_json(self) -> dict[str, Any]:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length == 0:
                return {}
            body = self.rfile.read(content_length)
            try:
                payload = json.loads(body.decode("utf-8"))
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON: {error}") from error
            if not isinstance(payload, dict):
                raise ValueError("Request body must be a JSON object")
            return payload

        def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def _send_error(self, status: HTTPStatus, message: str) -> None:
            self._send_json({"error": message}, status=status)

        def _serve_static(self, raw_path: str, root_dir: Path) -> None:
            requested = "/index.html" if raw_path == "/" else unquote(raw_path)
            relative = requested.lstrip("/")
            target = (root_dir / relative).resolve()
            if root_dir not in target.parents and target != root_dir:
                self._send_error(HTTPStatus.FORBIDDEN, "Forbidden path")
                return
            if not target.exists() or not target.is_file():
                self._send_error(HTTPStatus.NOT_FOUND, f"Static file not found: {relative}")
                return
            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            body = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return VoxelNavHandler


def _generate(payload: dict[str, Any]) -> dict[str, Any]:
    width = int(payload.get("width", 28))
    height = int(payload.get("height", 18))
    depth = int(payload.get("depth", 10))
    obstacle_ratio = float(payload.get("obstacle_ratio", 0.16))
    seed = int(payload.get("seed", 7))
    start = parse_coord(payload.get("start", [0, 0, 0]))
    goal = parse_coord(payload.get("goal", [width - 1, height - 1, depth - 1]))
    world = VoxelWorld.random(width, height, depth, obstacle_ratio, seed=seed, protected=(start, goal))
    return {"world": world.to_dict(), "start": list(start), "goal": list(goal)}


def _solve(payload: dict[str, Any]) -> dict[str, Any]:
    world_payload = payload.get("world")
    if not isinstance(world_payload, dict):
        generated = _generate(payload)
        world_payload = generated["world"]

    world = VoxelWorld.from_dict(world_payload)
    start = parse_coord(payload.get("start", [0, 0, 0]))
    goal = parse_coord(payload.get("goal", [world.width - 1, world.height - 1, world.depth - 1]))
    algorithm = str(payload.get("algorithm", "astar"))
    diagonal = bool(payload.get("diagonal", False))
    seed = payload.get("seed")
    result = solve_path(
        world,
        start,
        goal,
        algorithm=algorithm,
        diagonal=diagonal,
        seed=int(seed) if seed is not None else None,
    )
    return {
        "world": world.to_dict(),
        "start": list(start),
        "goal": list(goal),
        "result": result.to_dict(),
    }


def _benchmark(payload: dict[str, Any]) -> dict[str, Any]:
    algorithms = payload.get("algorithms", ["astar", "dijkstra", "rrt-star"])
    if isinstance(algorithms, str):
        algorithms = [name.strip() for name in algorithms.split(",") if name.strip()]
    return run_benchmark(
        cases=int(payload.get("cases", 5)),
        width=int(payload.get("width", 24)),
        height=int(payload.get("height", 16)),
        depth=int(payload.get("depth", 8)),
        obstacle_ratio=float(payload.get("obstacle_ratio", 0.14)),
        algorithms=list(algorithms),
        diagonal=bool(payload.get("diagonal", False)),
        seed=int(payload.get("seed", 7)),
    )

