# Algorithms

## Dijkstra

Dijkstra explores the voxel graph by increasing known path cost. It is complete and optimal for non-negative edge costs, but it has no directional knowledge of the goal.

In this project it is useful as a correctness baseline for A*.

## A*

A* uses the same graph model as Dijkstra but adds a Euclidean heuristic toward the goal. With the default admissible heuristic, it preserves shortest-path behavior while usually visiting fewer nodes.

Movement can be configured as:

- 6-neighbor axis movement.
- 26-neighbor movement with diagonals.

## RRT*

RRT* samples free 3D space, extends a tree toward samples, and rewires nearby nodes when a lower-cost parent is available. It is not a grid shortest-path baseline. It is included to show a motion-planning style algorithm that scales differently from exhaustive graph search.

The implementation uses the voxel grid for collision checks:

- Random sample from free cells.
- Nearest tree node by squared Euclidean distance.
- Step-limited steering.
- Line collision check through voxel cells.
- Nearby-node parent optimization and rewiring.

## Metrics

Each planner returns:

- `found`
- `distance`
- `elapsed_ms`
- `visited_nodes`
- `path`

These fields are used by the CLI, API, tests, and benchmark harness.

