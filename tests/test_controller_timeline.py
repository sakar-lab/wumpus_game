from wumpus_world.agents.random_agent import RandomAgent
from wumpus_world.core.actions import Action
from wumpus_world.core.controller import GameController
from wumpus_world.core.models import Position
from wumpus_world.core.world import WumpusWorld


def test_manual_action_appends_record_and_visual_previous_does_not_mutate_live_world():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    controller = GameController(world)
    controller.step_manual_action(Action.FORWARD)
    live_position = controller.live_world().agent.position
    record = controller.previous_move_visual()
    assert len(controller.timeline) == 1
    assert record.action == Action.FORWARD
    assert controller.live_world().agent.position == live_position


def test_bot_action_appends_record_and_real_action_from_old_view_continues_live():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    controller = GameController(world, RandomAgent(seed=1))
    controller.step_manual_action(Action.TURN_LEFT)
    controller.step_agent()
    controller.previous_move_visual()
    live_direction = controller.live_world().agent.direction
    controller.step_manual_action(Action.TURN_RIGHT)
    assert len(controller.timeline) == 3
    assert controller.is_viewing_live()
    assert controller.live_world().agent.direction == live_direction.turn_right()


def test_next_and_return_to_live():
    world = WumpusWorld.from_layout(4, Position(4, 4), Position(2, 2), set())
    controller = GameController(world)
    controller.step_manual_action(Action.TURN_LEFT)
    controller.step_manual_action(Action.TURN_RIGHT)
    first = controller.previous_move_visual()
    assert first.index == 2
    controller.previous_move_visual()
    second = controller.next_move_visual()
    assert second.index == 2
    controller.return_to_live()
    assert controller.is_viewing_live()

