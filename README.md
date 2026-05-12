# VoxelNav3D

3D path planning engine for drone and robot navigation. The environment is a voxel grid, and you can run different algorithms to find routes through it. There's also a small web viewer, a local JSON API, and a CLI.

## Features

- 3D voxel grid with collision checks
- Dijkstra and A* (6-neighbor and 26-neighbor)
- RRT* for sampling-based motion planning
- Benchmark runner that compares algorithms on the same maps
- CLI, JSON serialization, local API, and a canvas viewer
- Unit tests and GitHub Actions CI
- No dependencies beyond Python 3.11+

## Quick Start

```bash
make test
make solve
make benchmark
make serve
```

Then open:

```text
http://127.0.0.1:8000
```

If `make` is not available:

```bash
PYTHONPATH=backend python3 -m unittest discover -s tests
PYTHONPATH=backend python3 -m voxelnav3d serve --host 127.0.0.1 --port 8000
```

## CLI Examples

Generate a map:

```bash
PYTHONPATH=backend python3 -m voxelnav3d generate \
  --width 28 --height 18 --depth 10 \
  --obstacle-ratio 0.16 --seed 7 \
  --output examples/maps/generated.json
```

Solve a path:

```bash
PYTHONPATH=backend python3 -m voxelnav3d solve \
  --map examples/maps/demo.json \
  --algo astar \
  --start 0,0,0 \
  --goal 9,7,4 \
  --output examples/results/demo-solution.json
```

Run benchmarks:

```bash
PYTHONPATH=backend python3 -m voxelnav3d benchmark \
  --cases 10 \
  --algos astar,dijkstra,rrt-star \
  --output examples/results/benchmark.json
```

## API

Run the server:

```bash
PYTHONPATH=backend python3 -m voxelnav3d serve
```

Available endpoints:

- `GET /api/health`
- `POST /api/generate`
- `POST /api/solve`
- `POST /api/benchmark`

Example solve payload:

```json
{
  "width": 28,
  "height": 18,
  "depth": 10,
  "obstacle_ratio": 0.16,
  "algorithm": "astar",
  "diagonal": false,
  "seed": 7
}
```

## Docker

```bash
docker compose up --build
```

Open:

```text
http://127.0.0.1:8000
```

## Repository Layout

```text
backend/voxelnav3d/
  algorithms/       Dijkstra, A*, RRT*
  api.py            Local JSON API and static viewer server
  benchmark.py      Repeatable benchmark harness
  cli.py            Command line entrypoint
  world.py          Voxel grid model and collision checks
viewer/             Static canvas-based 3D visualization
tests/              Unit tests
examples/           Demo maps and generated results
docs/               Architecture and algorithm notes
```

## Roadmap

- Add octree-backed sparse worlds for larger scenes.
- Add dynamic obstacles and incremental replanning.
- Add path smoothing and clearance-aware routing.
- Export benchmark tables as CSV.
- Add a WebGL viewer for denser maps.

