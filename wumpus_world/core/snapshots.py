from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Percept, Position

if TYPE_CHECKING:
    from wumpus_world.agents.base_agent import DecisionTrace


@dataclass(frozen=True)
class WorldSnapshot:
    agent_position: Position
    agent_direction: Direction
    has_arrow: bool
    has_gold: bool
    alive: bool
    score: int
    done: bool
    visited_squares: set[Position]
    wumpus_alive: bool
    wumpus_position: Position
    gold_position: Position | None
    pits: set[Position]


@dataclass
class MoveRecord:
    index: int
    world_snapshot_before: WorldSnapshot
    world_snapshot_after: WorldSnapshot
    percept_before: Percept
    percept_after: Percept
    action: Action
    reward_delta: int
    total_score: int
    done: bool
    decision_trace: "DecisionTrace | None"

