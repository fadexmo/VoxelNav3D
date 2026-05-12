from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from random import Random
from typing import Any, Iterable

from .models import Coord

AXIS_OFFSETS: tuple[Coord, ...] = (
    (1, 0, 0),
    (-1, 0, 0),
    (0, 1, 0),
    (0, -1, 0),
    (0, 0, 1),
    (0, 0, -1),
)

DIAGONAL_OFFSETS: tuple[Coord, ...] = tuple(
    offset
    for offset in product((-1, 0, 1), repeat=3)
    if offset != (0, 0, 0)
)


@dataclass(frozen=True)
class VoxelWorld:
    width: int
    height: int
    depth: int
    obstacles: frozenset[Coord]

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0 or self.depth <= 0:
            raise ValueError("World dimensions must be positive")
        invalid = [cell for cell in self.obstacles if not self.in_bounds(cell)]
        if invalid:
            raise ValueError(f"Obstacle outside world bounds: {invalid[0]}")

    @property
    def volume(self) -> int:
        return self.width * self.height * self.depth

    @property
    def free_cells(self) -> int:
        return self.volume - len(self.obstacles)

    def in_bounds(self, cell: Coord) -> bool:
        x, y, z = cell
        return 0 <= x < self.width and 0 <= y < self.height and 0 <= z < self.depth

    def is_free(self, cell: Coord) -> bool:
        return self.in_bounds(cell) and cell not in self.obstacles

    def neighbors(self, cell: Coord, diagonal: bool = False) -> Iterable[Coord]:
        offsets = DIAGONAL_OFFSETS if diagonal else AXIS_OFFSETS
        for dx, dy, dz in offsets:
            candidate = (cell[0] + dx, cell[1] + dy, cell[2] + dz)
            if self.is_free(candidate):
                yield candidate

    def line_cells(self, start: Coord, end: Coord) -> tuple[Coord, ...]:
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        dz = end[2] - start[2]
        steps = max(abs(dx), abs(dy), abs(dz))
        if steps == 0:
            return (start,)

        cells: list[Coord] = []
        for step in range(steps + 1):
            ratio = step / steps
            cell = (
                round(start[0] + dx * ratio),
                round(start[1] + dy * ratio),
                round(start[2] + dz * ratio),
            )
            if not cells or cells[-1] != cell:
                cells.append(cell)
        return tuple(cells)

    def is_line_free(self, start: Coord, end: Coord) -> bool:
        return all(self.is_free(cell) for cell in self.line_cells(start, end))

    def to_dict(self) -> dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "depth": self.depth,
            "obstacles": [list(cell) for cell in sorted(self.obstacles)],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VoxelWorld":
        try:
            width = int(data["width"])
            height = int(data["height"])
            depth = int(data["depth"])
            raw_obstacles = data.get("obstacles", [])
        except KeyError as error:
            raise ValueError(f"Missing world field: {error.args[0]}") from error

        obstacles = frozenset(_parse_coord(cell) for cell in raw_obstacles)
        return cls(width=width, height=height, depth=depth, obstacles=obstacles)

    @classmethod
    def random(
        cls,
        width: int,
        height: int,
        depth: int,
        obstacle_ratio: float,
        seed: int | None = None,
        protected: Iterable[Coord] = (),
    ) -> "VoxelWorld":
        if not 0 <= obstacle_ratio < 1:
            raise ValueError("obstacle_ratio must be in [0, 1)")

        rng = Random(seed)
        protected_cells = set(protected)
        obstacles: set[Coord] = set()
        for x in range(width):
            for y in range(height):
                for z in range(depth):
                    cell = (x, y, z)
                    if cell not in protected_cells and rng.random() < obstacle_ratio:
                        obstacles.add(cell)

        return cls(width=width, height=height, depth=depth, obstacles=frozenset(obstacles))


def _parse_coord(value: Any) -> Coord:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError(f"Invalid coordinate: {value!r}")
    return (int(value[0]), int(value[1]), int(value[2]))


def parse_coord(value: str | list[int] | tuple[int, int, int]) -> Coord:
    if isinstance(value, str):
        parts = value.split(",")
        if len(parts) != 3:
            raise ValueError(f"Coordinate must be formatted as x,y,z: {value!r}")
        return (int(parts[0]), int(parts[1]), int(parts[2]))
    return _parse_coord(value)

