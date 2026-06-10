from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Position
from wumpus_world.core.world import WumpusWorld


def test_grab_gold():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(1, 1), set())
    world.step(Action.GRAB)
    assert world.agent.has_gold
    assert world.gold_position is None


def test_shoot_kills_wumpus_in_line():
    world = WumpusWorld.from_layout(4, Position(3, 1), Position(4, 4), set())
    percept, reward, done, info = world.step(Action.SHOOT)
    assert not world.agent.has_arrow
    assert not world.wumpus_alive
    assert percept.scream
    assert reward == -11
    assert not done
    assert info["killed_wumpus"]


def test_death_by_pit_and_wumpus():
    pit_world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), {Position(2, 1)})
    _, reward, done, info = pit_world.step(Action.FORWARD)
    assert done and not pit_world.agent.alive
    assert reward == -1001
    assert info["death"] == "pit"

    wumpus_world = WumpusWorld.from_layout(4, Position(2, 1), Position(2, 2), set())
    _, reward, done, info = wumpus_world.step(Action.FORWARD)
    assert done and not wumpus_world.agent.alive
    assert reward == -1001
    assert info["death"] == "wumpus"


def test_climb_with_and_without_gold():
    no_gold = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    _, reward, done, _ = no_gold.step(Action.CLIMB)
    assert done
    assert reward == -1

    with_gold = WumpusWorld.from_layout(4, Position(4, 4), Position(1, 1), set())
    with_gold.step(Action.GRAB)
    _, reward, done, _ = with_gold.step(Action.CLIMB)
    assert done
    assert reward == 999

