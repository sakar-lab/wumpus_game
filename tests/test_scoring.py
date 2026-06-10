from wumpus_world.core.actions import Action
from wumpus_world.core.models import Position
from wumpus_world.core.world import WumpusWorld


def test_score_is_cumulative_and_step_returns_delta():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(1, 1), set())
    _, reward, _, _ = world.step(Action.TURN_LEFT)
    assert reward == -1
    assert world.score == -1
    _, reward, _, _ = world.step(Action.GRAB)
    assert reward == -1
    assert world.score == -2
    _, reward, _, _ = world.step(Action.CLIMB)
    assert reward == 999
    assert world.score == 997

