from __future__ import annotations

from wumpus_world.agents.base_agent import Agent
from wumpus_world.core.actions import Action
from wumpus_world.core.models import WorldConfig
from wumpus_world.core.snapshots import MoveRecord
from wumpus_world.core.world import WumpusWorld


class GameController:
    def __init__(self, world: WumpusWorld, agent: Agent | None = None):
        self._world = world
        self._initial_world = world.clone_initial()
        self.agent = agent
        self.timeline: list[MoveRecord] = []
        self._display_index: int | None = None
        if self.agent:
            self.agent.reset(world.config.grid_size)

    def live_world(self) -> WumpusWorld:
        return self._world

    def current_display_record(self) -> MoveRecord | None:
        if self._display_index is None:
            return self.timeline[-1] if self.timeline else None
        if not self.timeline:
            return None
        return self.timeline[self._display_index]

    def is_viewing_live(self) -> bool:
        return self._display_index is None

    def return_to_live(self) -> None:
        self._display_index = None

    def previous_move_visual(self) -> MoveRecord | None:
        if not self.timeline:
            return None
        if self._display_index is None:
            self._display_index = len(self.timeline) - 1
        else:
            self._display_index = max(0, self._display_index - 1)
        return self.timeline[self._display_index]

    def next_move_visual(self) -> MoveRecord | None:
        if not self.timeline:
            return None
        if self._display_index is None:
            return self.timeline[-1]
        if self._display_index >= len(self.timeline) - 1:
            self._display_index = None
            return self.timeline[-1]
        self._display_index += 1
        return self.timeline[self._display_index]

    def step_manual_action(self, action: Action) -> MoveRecord:
        self.return_to_live()
        percept_before = self._world.perceive()
        snapshot_before = self._world.snapshot()
        percept_after, reward_delta, done, info = self._world.step(action)
        snapshot_after = self._world.snapshot()
        record = MoveRecord(
            index=len(self.timeline) + 1,
            world_snapshot_before=snapshot_before,
            world_snapshot_after=snapshot_after,
            percept_before=percept_before,
            percept_after=percept_after,
            action=action,
            reward_delta=reward_delta,
            total_score=self._world.score,
            done=done,
            decision_trace=None,
        )
        self.timeline.append(record)
        return record

    def step_agent(self) -> MoveRecord:
        if self.agent is None:
            raise ValueError("No agent configured")
        self.return_to_live()
        percept_before = self._world.perceive()
        decision = self.agent.decide(percept_before)
        snapshot_before = self._world.snapshot()
        percept_after, reward_delta, done, info = self._world.step(decision.action)
        self.agent.observe_result(decision.action, percept_after, reward_delta, done, info)
        snapshot_after = self._world.snapshot()
        record = MoveRecord(
            index=len(self.timeline) + 1,
            world_snapshot_before=snapshot_before,
            world_snapshot_after=snapshot_after,
            percept_before=percept_before,
            percept_after=percept_after,
            action=decision.action,
            reward_delta=reward_delta,
            total_score=self._world.score,
            done=done,
            decision_trace=decision.trace,
        )
        self.timeline.append(record)
        return record

    def reset_same_world(self) -> None:
        self._world = self._initial_world.clone_initial()
        self.timeline.clear()
        self.return_to_live()
        if self.agent:
            self.agent.reset(self._world.config.grid_size)

    def new_world(self, config: WorldConfig) -> None:
        self._world = WumpusWorld(config)
        self._initial_world = self._world.clone_initial()
        self.timeline.clear()
        self.return_to_live()
        if self.agent:
            self.agent.reset(self._world.config.grid_size)

