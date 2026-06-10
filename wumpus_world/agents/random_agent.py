from __future__ import annotations

import random

from wumpus_world.agents.base_agent import Agent, AgentDecision, CandidateActionTrace, DecisionTrace
from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position


class RandomAgent(Agent):
    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)
        self.reset(4)

    def reset(self, grid_size: int) -> None:
        self.grid_size = grid_size
        self.time = 0
        self.position = Position(1, 1)
        self.direction = Direction.EAST
        self.visited = {self.position}

    def decide(self, percept: Percept) -> AgentDecision:
        actions = list(Action)
        action = self.rng.choice(actions)
        trace = DecisionTrace(
            step_index=self.time + 1,
            time=self.time,
            percept=percept,
            estimated_position=self.position,
            estimated_direction=self.direction,
            kb_sentences_added=[],
            entailment_queries=[],
            known_safe_squares=set(self.visited),
            known_unsafe_squares=set(),
            unknown_squares=set(),
            visited_squares=set(self.visited),
            candidate_actions=[
                CandidateActionTrace(candidate, "RandomAgent considered this lecture action.", accepted=candidate == action)
                for candidate in actions
            ],
            selected_action=action,
            selected_reason="Selected random valid action.",
            planned_route=[],
            planned_actions=[],
        )
        return AgentDecision(action, trace)

    def observe_result(self, action, percept_after, reward_delta, done, info) -> None:
        self.time += 1
        if action == Action.TURN_LEFT:
            self.direction = self.direction.turn_left()
        elif action == Action.TURN_RIGHT:
            self.direction = self.direction.turn_right()
        elif action == Action.FORWARD and not info.get("bump") and not done:
            self.position = self.position.moved(self.direction)
            self.visited.add(self.position)

