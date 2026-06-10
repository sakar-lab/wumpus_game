from wumpus_world.core.models import Position
from wumpus_world.logic.expressions import Biconditional, Not, Or
from wumpus_world.logic.symbols import breeze_symbol, pit_symbol, safe_symbol, stench_symbol, wumpus_symbol
from wumpus_world.logic.wumpus_axioms import breeze_axioms, start_axioms, stench_axioms


def test_breeze_axioms_use_valid_neighbors():
    axioms = list(breeze_axioms(4))
    expected = Biconditional(breeze_symbol(Position(1, 1)), Or(pit_symbol(Position(1, 2)), pit_symbol(Position(2, 1))))
    assert expected in axioms


def test_stench_axioms_include_current_and_valid_neighbors():
    axioms = list(stench_axioms(4))
    expected = Biconditional(
        stench_symbol(Position(1, 1)),
        Or(wumpus_symbol(Position(1, 1)), wumpus_symbol(Position(1, 2)), wumpus_symbol(Position(2, 1))),
    )
    assert expected in axioms


def test_start_axioms_safe_no_pit_no_wumpus():
    start = Position(1, 1)
    axioms = start_axioms()
    assert Not(pit_symbol(start)) in axioms
    assert Not(wumpus_symbol(start)) in axioms
    assert safe_symbol(start) in axioms

