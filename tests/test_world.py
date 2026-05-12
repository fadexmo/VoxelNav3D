from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from voxelnav3d.world import VoxelWorld, parse_coord


class VoxelWorldTests(unittest.TestCase):
    def test_random_generation_is_deterministic(self) -> None:
        protected = ((0, 0, 0), (5, 5, 2))
        first = VoxelWorld.random(6, 6, 3, 0.2, seed=42, protected=protected)
        second = VoxelWorld.random(6, 6, 3, 0.2, seed=42, protected=protected)

        self.assertEqual(first, second)
        self.assertTrue(first.is_free((0, 0, 0)))
        self.assertTrue(first.is_free((5, 5, 2)))

    def test_neighbors_respect_obstacles_and_bounds(self) -> None:
        world = VoxelWorld(3, 3, 2, frozenset({(1, 0, 0)}))

        neighbors = set(world.neighbors((0, 0, 0)))

        self.assertNotIn((1, 0, 0), neighbors)
        self.assertNotIn((-1, 0, 0), neighbors)
        self.assertIn((0, 1, 0), neighbors)
        self.assertIn((0, 0, 1), neighbors)

    def test_line_collision_check(self) -> None:
        world = VoxelWorld(5, 1, 1, frozenset({(2, 0, 0)}))

        self.assertFalse(world.is_line_free((0, 0, 0), (4, 0, 0)))
        self.assertTrue(world.is_line_free((0, 0, 0), (1, 0, 0)))

    def test_serialization_roundtrip(self) -> None:
        world = VoxelWorld(4, 3, 2, frozenset({(1, 1, 0), (2, 2, 1)}))

        self.assertEqual(VoxelWorld.from_dict(world.to_dict()), world)

    def test_parse_coord(self) -> None:
        self.assertEqual(parse_coord("1,2,3"), (1, 2, 3))
        self.assertEqual(parse_coord([4, 5, 6]), (4, 5, 6))


if __name__ == "__main__":
    unittest.main()

