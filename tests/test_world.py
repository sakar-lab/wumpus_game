from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Position, WorldConfig
from wumpus_world.core.world import WumpusWorld
from wumpus_world.gui.play_app import WumpusPlayApp


def test_initial_state_and_random_seed_reproducible():
    first = WumpusWorld(WorldConfig(seed=7))
    second = WumpusWorld(WorldConfig(seed=7))
    assert first.agent.position == Position(1, 1)
    assert first.agent.direction == Direction.EAST
    assert first.agent.has_arrow
    assert Position(1, 1) not in first.pits
    assert first.wumpus_position == second.wumpus_position
    assert first.gold_position == second.gold_position
    assert first.pits == second.pits


def test_generated_gold_is_not_in_a_pit():
    for seed in range(100):
        world = WumpusWorld(WorldConfig(seed=seed))
        assert world.gold_position not in world.pits


def test_from_layout_is_deterministic():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 1), {Position(3, 3)})
    assert world.wumpus_position == Position(4, 4)
    assert world.gold_position == Position(2, 1)
    assert world.pits == {Position(3, 3)}


def test_from_layout_removes_pit_from_gold_square():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 1), {Position(2, 1), Position(3, 3)})
    assert world.gold_position == Position(2, 1)
    assert world.pits == {Position(3, 3)}


def test_forward_and_bump():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    world.step(Action.FORWARD)
    assert world.agent.position == Position(2, 1)
    world.agent.direction = Direction.SOUTH
    percept, reward, done, info = world.step(Action.FORWARD)
    assert world.agent.position == Position(2, 1)
    assert percept.bump
    assert reward == -1
    assert not done
    assert info["bump"]


def test_turning():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    world.step(Action.TURN_LEFT)
    assert world.agent.direction == Direction.NORTH
    world.step(Action.TURN_RIGHT)
    assert world.agent.direction == Direction.EAST


def test_play_app_turn_actions_for_absolute_movement():
    app = WumpusPlayApp.__new__(WumpusPlayApp)
    assert app._turn_actions(Direction.EAST, Direction.NORTH) == [Action.TURN_LEFT]
    assert app._turn_actions(Direction.EAST, Direction.SOUTH) == [Action.TURN_RIGHT]
    assert app._turn_actions(Direction.EAST, Direction.WEST) == [Action.TURN_RIGHT, Action.TURN_RIGHT]
