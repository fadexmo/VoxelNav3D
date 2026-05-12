# Architecture

VoxelNav3D is split into a small set of explicit layers.

## Core Model

`VoxelWorld` owns the dimensions and obstacle set. It provides:

- Bounds checks.
- Free-cell checks.
- 6-neighbor and 26-neighbor traversal.
- Discrete line collision checks for RRT* edges.
- JSON serialization.

Coordinates are represented as `(x, y, z)` integer tuples.

## Algorithms

The planner layer receives a `VoxelWorld`, a start coordinate, a goal coordinate, and an algorithm name. It returns a `PathResult` containing:

- Whether a path was found.
- The path as a coordinate list.
- Distance.
- Runtime in milliseconds.
- Visited node count.
- Algorithm-specific metadata.

## Interfaces

The same backend core is exposed through:

- CLI commands for generated maps, solving, benchmarking, and serving.
- JSON API endpoints for the viewer and automation.
- Unit tests that call the core directly.

The viewer does not implement pathfinding. It only sends world and query parameters to the backend, then renders the returned path.

## Data Flow

```text
viewer or CLI
  -> world generation or JSON map loading
  -> algorithm selection
  -> planner execution
  -> PathResult JSON
  -> metrics and visualization
```

The viewer doesn't implement any pathfinding - it just renders what the backend returns.

