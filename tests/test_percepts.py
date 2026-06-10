from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Position
from wumpus_world.core.world import WumpusWorld


def test_stench_breeze_and_glitter():
    world = WumpusWorld.from_layout(4, Position(2, 1), Position(1, 1), {Position(1, 2)})
    percept = world.perceive()
    assert percept.stench
    assert percept.breeze
    assert percept.glitter
    world.step(Action.GRAB)
    assert not world.perceive().glitter


def test_non_adjacent_wumpus_no_stench_and_no_pit_no_breeze():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    percept = world.perceive()
    assert not percept.stench
    assert not percept.breeze


def test_current_square_with_living_wumpus_gives_stench():
    world = WumpusWorld.from_layout(4, Position(2, 1), Position(4, 4), set())
    world.step(Action.FORWARD)
    assert world.perceive().stench


def test_bump_and_scream_last_one_percept():
    world = WumpusWorld.from_layout(4, Position(3, 1), Position(4, 4), set())
    world.agent.direction = Direction.SOUTH
    percept, *_ = world.step(Action.FORWARD)
    assert percept.bump
    assert not world.perceive().bump

    world.agent.direction = Direction.EAST
    percept, *_ = world.step(Action.SHOOT)
    assert percept.scream
    assert not world.perceive().scream

