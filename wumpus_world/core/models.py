from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Direction(Enum):
    NORTH = "NORTH"
    EAST = "EAST"
    SOUTH = "SOUTH"
    WEST = "WEST"

    def turn_left(self) -> "Direction":
        order = [Direction.NORTH, Direction.WEST, Direction.SOUTH, Direction.EAST]
        return order[(order.index(self) + 1) % len(order)]

    def turn_right(self) -> "Direction":
        order = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
        return order[(order.index(self) + 1) % len(order)]

    def delta(self) -> tuple[int, int]:
        return {
            Direction.NORTH: (0, 1),
            Direction.EAST: (1, 0),
            Direction.SOUTH: (0, -1),
            Direction.WEST: (-1, 0),
        }[self]


@dataclass(frozen=True, order=True)
class Position:
    x: int
    y: int

    def neighbors(self, grid_size: int) -> set["Position"]:
        candidates = [
            Position(self.x + 1, self.y),
            Position(self.x - 1, self.y),
            Position(self.x, self.y + 1),
            Position(self.x, self.y - 1),
        ]
        return {pos for pos in candidates if 1 <= pos.x <= grid_size and 1 <= pos.y <= grid_size}

    def moved(self, direction: Direction) -> "Position":
        dx, dy = direction.delta()
        return Position(self.x + dx, self.y + dy)

    def __str__(self) -> str:
        return f"[{self.x},{self.y}]"


@dataclass
class AgentState:
    position: Position
    direction: Direction
    has_arrow: bool
    has_gold: bool
    alive: bool


@dataclass
class WorldConfig:
    grid_size: int = 4
    pit_probability: float = 0.2
    seed: int | None = None


@dataclass(frozen=True)
class Percept:
    stench: bool
    breeze: bool
    glitter: bool
    bump: bool
    scream: bool

    def as_list(self) -> list[bool]:
        return [self.stench, self.breeze, self.glitter, self.bump, self.scream]

    def __str__(self) -> str:
        names = ["stench", "breeze", "glitter", "bump", "scream"]
        active = [name for name, value in zip(names, self.as_list()) if value]
        return ", ".join(active) if active else "none"

