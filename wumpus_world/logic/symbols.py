from __future__ import annotations

from wumpus_world.core.models import Position
from wumpus_world.logic.expressions import Symbol


def pit_symbol(pos: Position) -> Symbol:
    return Symbol(f"P_{pos.x}_{pos.y}")


def wumpus_symbol(pos: Position) -> Symbol:
    return Symbol(f"W_{pos.x}_{pos.y}")


def breeze_symbol(pos: Position) -> Symbol:
    return Symbol(f"B_{pos.x}_{pos.y}")


def stench_symbol(pos: Position) -> Symbol:
    return Symbol(f"S_{pos.x}_{pos.y}")


def safe_symbol(pos: Position) -> Symbol:
    return Symbol(f"OK_{pos.x}_{pos.y}")


def visited_symbol(pos: Position) -> Symbol:
    return Symbol(f"VISITED_{pos.x}_{pos.y}")

