from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .world import VoxelWorld


def read_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path: str | Path, data: dict[str, Any] | list[Any]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.write("\n")


def load_world(path: str | Path) -> VoxelWorld:
    return VoxelWorld.from_dict(read_json(path))


def save_world(path: str | Path, world: VoxelWorld) -> None:
    write_json(path, world.to_dict())

