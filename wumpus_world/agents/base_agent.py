from __future__ import annotations

from dataclasses import dataclass

from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position


@dataclass
class EntailmentQueryTrace:
    query: str
    result: bool
    explanation: str | None = None


@dataclass
class CandidateActionTrace:
    action: Action
    reason: str
    score: int | None = None
    accepted: bool = False


@dataclass
class DecisionTrace:
    step_index: int
    time: int
    percept: Percept
    estimated_position: Position
    estimated_direction: Direction
    kb_sentences_added: list[str]
    entailment_queries: list[EntailmentQueryTrace]
    known_safe_squares: set[Position]
    known_unsafe_squares: set[Position]
    unknown_squares: set[Position]
    visited_squares: set[Position]
    candidate_actions: list[CandidateActionTrace]
    selected_action: Action
    selected_reason: str
    planned_route: list[Position]
    planned_actions: list[Action]


@dataclass
class AgentDecision:
    action: Action
    trace: DecisionTrace


class Agent:
    def reset(self, grid_size: int) -> None:
        raise NotImplementedError

    def decide(self, percept: Percept) -> AgentDecision:
        raise NotImplementedError

    def observe_result(
        self,
        action: Action,
        percept_after: Percept,
        reward_delta: int,
        done: bool,
        info: dict,
    ) -> None:
        raise NotImplementedError

    def debug_state(self) -> dict:
        return {}

