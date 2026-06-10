from __future__ import annotations

from wumpus_world.agents.base_agent import Agent, AgentDecision, DecisionTrace
from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position


class ManualAgent(Agent):
    def reset(self, grid_size: int) -> None:
        self.grid_size = grid_size

    def decide(self, percept: Percept) -> AgentDecision:
        trace = DecisionTrace(
            step_index=0,
            time=0,
            percept=percept,
            estimated_position=Position(1, 1),
            estimated_direction=Direction.EAST,
            kb_sentences_added=[],
            entailment_queries=[],
            known_safe_squares={Position(1, 1)},
            known_unsafe_squares=set(),
            unknown_squares=set(),
            visited_squares={Position(1, 1)},
            candidate_actions=[],
            selected_action=Action.TURN_RIGHT,
            selected_reason="ManualAgent is a placeholder; GUI buttons bypass it.",
            planned_route=[],
            planned_actions=[],
        )
        return AgentDecision(Action.TURN_RIGHT, trace)

    def observe_result(self, action, percept_after, reward_delta, done, info) -> None:
        return None

