from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from voxelnav3d.algorithms import solve_path
from voxelnav3d.algorithms.grid import astar, dijkstra
from voxelnav3d.algorithms.rrt_star import rrt_star
from voxelnav3d.world import VoxelWorld


class AlgorithmTests(unittest.TestCase):
    def test_astar_and_dijkstra_find_same_shortest_grid_path(self) -> None:
        world = VoxelWorld(5, 5, 1, frozenset())
        start = (0, 0, 0)
        goal = (4, 4, 0)

        astar_result = astar(world, start, goal)
        dijkstra_result = dijkstra(world, start, goal)

        self.assertTrue(astar_result.found)
        self.assertTrue(dijkstra_result.found)
        self.assertEqual(astar_result.distance, dijkstra_result.distance)
        self.assertEqual(len(astar_result.path), 9)

    def test_obstacle_wall_forces_gap_route(self) -> None:
        obstacles = {(2, y, 0) for y in range(5) if y != 3}
        world = VoxelWorld(5, 5, 1, frozenset(obstacles))

        result = solve_path(world, (0, 0, 0), (4, 4, 0), algorithm="astar")

        self.assertTrue(result.found)
        self.assertIn((2, 3, 0), result.path)
        self.assertNotIn((2, 2, 0), result.path)

    def test_unsolved_world_returns_not_found(self) -> None:
        world = VoxelWorld(3, 3, 1, frozenset({(1, 0, 0), (1, 1, 0), (1, 2, 0)}))

        result = solve_path(world, (0, 1, 0), (2, 1, 0), algorithm="dijkstra")

        self.assertFalse(result.found)
        self.assertEqual(result.path, ())

    def test_rrt_star_finds_empty_world_route(self) -> None:
        world = VoxelWorld(6, 6, 3, frozenset())

        result = rrt_star(world, (0, 0, 0), (5, 5, 2), iterations=600, step_size=3, seed=3)

        self.assertTrue(result.found)
        self.assertEqual(result.path[0], (0, 0, 0))
        self.assertEqual(result.path[-1], (5, 5, 2))


if __name__ == "__main__":
    unittest.main()

