# Benchmarks

The benchmark harness generates repeatable random worlds and runs selected algorithms on the same start and goal.

Default command:

```bash
PYTHONPATH=backend python3 -m voxelnav3d benchmark
```

Output is written to:

```text
examples/results/benchmark.json
```

The JSON contains:

- Configuration.
- Per-algorithm summary.
- Raw row data for every case.

Useful comparisons:

- A* vs Dijkstra visited nodes.
- A* vs Dijkstra runtime on sparse and dense worlds.
- RRT* success rate as obstacle density increases.
- 6-neighbor vs 26-neighbor movement.

Example:

```bash
PYTHONPATH=backend python3 -m voxelnav3d benchmark \
  --cases 25 \
  --width 36 \
  --height 24 \
  --depth 12 \
  --obstacle-ratio 0.22 \
  --algos astar,dijkstra,rrt-star \
  --output examples/results/dense-worlds.json
```

