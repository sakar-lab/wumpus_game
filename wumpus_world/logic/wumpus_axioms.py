from __future__ import annotations

from itertools import combinations

from wumpus_world.core.models import Position
from wumpus_world.logic.expressions import Biconditional, Not, Or
from wumpus_world.logic.symbols import (
    breeze_symbol,
    pit_symbol,
    safe_symbol,
    stench_symbol,
    wumpus_symbol,
)


def all_positions(grid_size: int) -> list[Position]:
    return [Position(x, y) for x in range(1, grid_size + 1) for y in range(1, grid_size + 1)]


def breeze_axioms(grid_size: int):
    for pos in all_positions(grid_size):
        yield Biconditional(
            breeze_symbol(pos),
            Or(*(pit_symbol(neighbor) for neighbor in sorted(pos.neighbors(grid_size)))),
        )


def stench_axioms(grid_size: int):
    for pos in all_positions(grid_size):
        cells = {pos} | pos.neighbors(grid_size)
        yield Biconditional(
            stench_symbol(pos),
            Or(*(wumpus_symbol(cell) for cell in sorted(cells))),
        )


def safety_axioms(grid_size: int):
    for pos in all_positions(grid_size):
        yield Biconditional(
            safe_symbol(pos),
            Not(Or(pit_symbol(pos), wumpus_symbol(pos))),
        )


def start_axioms():
    start = Position(1, 1)
    return [Not(pit_symbol(start)), Not(wumpus_symbol(start)), safe_symbol(start)]


def wumpus_uniqueness_axioms(grid_size: int):
    positions = all_positions(grid_size)
    at_least_one = Or(*(wumpus_symbol(pos) for pos in positions))
    yield at_least_one
    for left, right in combinations(positions, 2):
        yield Not(wumpus_symbol(left) & wumpus_symbol(right))


def background_axioms(grid_size: int, include_wumpus_uniqueness: bool = False):
    yield from breeze_axioms(grid_size)
    yield from stench_axioms(grid_size)
    yield from safety_axioms(grid_size)
    yield from start_axioms()
    if include_wumpus_uniqueness:
        yield from wumpus_uniqueness_axioms(grid_size)

