from __future__ import annotations

from wumpus_world.core.models import Direction, Percept, Position
from wumpus_world.core.snapshots import WorldSnapshot


ARROWS = {
    Direction.NORTH: "^",
    Direction.EAST: ">",
    Direction.SOUTH: "v",
    Direction.WEST: "<",
}


def render_snapshot(snapshot: WorldSnapshot, percept: Percept | None = None, reveal: bool = False) -> str:
    rows: list[str] = []
    for y in range(4, 0, -1):
        cells: list[str] = []
        for x in range(1, 5):
            pos = Position(x, y)
            parts = [f"{x},{y}"]
            if pos == snapshot.agent_position:
                parts.append(f"A{ARROWS[snapshot.agent_direction]}")
                if percept:
                    if percept.stench:
                        parts.append("S")
                    if percept.breeze:
                        parts.append("B")
                    if percept.glitter:
                        parts.append("*")
            elif pos in snapshot.visited_squares:
                parts.append(".")
            if reveal:
                if pos == snapshot.wumpus_position:
                    parts.append("W" if snapshot.wumpus_alive else "w")
                if pos in snapshot.pits:
                    parts.append("P")
                if snapshot.gold_position == pos:
                    parts.append("G")
            cells.append(" ".join(parts).ljust(12))
        rows.append("|".join(cells))
    return "\n".join(rows)

