from __future__ import annotations

import random
from copy import deepcopy

from wumpus_world.core.actions import Action
from wumpus_world.core.models import AgentState, Direction, Percept, Position, WorldConfig
from wumpus_world.core.rendering import render_snapshot
from wumpus_world.core.snapshots import WorldSnapshot

START = Position(1, 1)


class WumpusWorld:
    def __init__(self, config: WorldConfig):
        self.config = config
        self._rng = random.Random(config.seed)
        self._initial_layout = self._generate_layout()
        self._load_layout(*self._initial_layout)

    @classmethod
    def from_layout(
        cls,
        grid_size: int,
        wumpus: Position,
        gold: Position,
        pits: set[Position],
        agent_position: Position = START,
        agent_direction: Direction = Direction.EAST,
    ) -> "WumpusWorld":
        world = cls.__new__(cls)
        world.config = WorldConfig(grid_size=grid_size)
        world._rng = random.Random(None)
        clean_pits = {pit for pit in pits if pit != gold}
        world._initial_layout = (wumpus, gold, clean_pits, agent_position, agent_direction)
        world._load_layout(wumpus, gold, clean_pits, agent_position, agent_direction)
        return world

    def clone_initial(self) -> "WumpusWorld":
        wumpus, gold, pits, agent_position, agent_direction = self._initial_layout
        return WumpusWorld.from_layout(
            self.config.grid_size,
            wumpus,
            gold,
            set(pits),
            agent_position,
            agent_direction,
        )

    def _all_positions(self) -> list[Position]:
        return [
            Position(x, y)
            for x in range(1, self.config.grid_size + 1)
            for y in range(1, self.config.grid_size + 1)
        ]

    def _generate_layout(self) -> tuple[Position, Position, set[Position], Position, Direction]:
        positions = [pos for pos in self._all_positions() if pos != START]
        wumpus = self._rng.choice(positions)
        gold = self._rng.choice(positions)
        pits = {
            pos
            for pos in positions
            if pos != gold
            if self._rng.random() < self.config.pit_probability
        }
        return wumpus, gold, pits, START, Direction.EAST

    def _load_layout(
        self,
        wumpus: Position,
        gold: Position,
        pits: set[Position],
        agent_position: Position,
        agent_direction: Direction,
    ) -> None:
        self.wumpus_position = wumpus
        self.gold_position: Position | None = gold
        self.pits = {pit for pit in pits if pit != gold}
        self.agent = AgentState(agent_position, agent_direction, True, False, True)
        self.wumpus_alive = True
        self.score = 0
        self.done = False
        self.visited_squares: set[Position] = {agent_position}
        self._last_bump = False
        self._last_scream = False

    def _inside(self, pos: Position) -> bool:
        return 1 <= pos.x <= self.config.grid_size and 1 <= pos.y <= self.config.grid_size

    def perceive(self) -> Percept:
        pos = self.agent.position
        wumpus_cells = {self.wumpus_position} | self.wumpus_position.neighbors(self.config.grid_size)
        percept = Percept(
            stench=self.wumpus_alive and pos in wumpus_cells,
            breeze=any(neighbor in self.pits for neighbor in pos.neighbors(self.config.grid_size)),
            glitter=self.gold_position == pos,
            bump=self._last_bump,
            scream=self._last_scream,
        )
        self._last_bump = False
        self._last_scream = False
        return percept

    def step(self, action: Action) -> tuple[Percept, int, bool, dict]:
        if self.done:
            return self.perceive(), 0, True, {"ignored": "game already done"}

        reward = -1
        info: dict = {"action": action.value}
        self._last_bump = False
        self._last_scream = False

        if action == Action.FORWARD:
            target = self.agent.position.moved(self.agent.direction)
            if not self._inside(target):
                self._last_bump = True
                info["bump"] = True
            else:
                self.agent.position = target
                self.visited_squares.add(target)
                if target in self.pits:
                    self.agent.alive = False
                    self.done = True
                    reward -= 1000
                    info["death"] = "pit"
                elif self.wumpus_alive and target == self.wumpus_position:
                    self.agent.alive = False
                    self.done = True
                    reward -= 1000
                    info["death"] = "wumpus"
        elif action == Action.TURN_LEFT:
            self.agent.direction = self.agent.direction.turn_left()
        elif action == Action.TURN_RIGHT:
            self.agent.direction = self.agent.direction.turn_right()
        elif action == Action.GRAB:
            if self.gold_position == self.agent.position:
                self.agent.has_gold = True
                self.gold_position = None
                info["grabbed_gold"] = True
        elif action == Action.SHOOT:
            if self.agent.has_arrow:
                self.agent.has_arrow = False
                reward -= 10
                if self._wumpus_in_line_of_fire():
                    self.wumpus_alive = False
                    self._last_scream = True
                    info["killed_wumpus"] = True
        elif action == Action.CLIMB:
            if self.agent.position == START:
                self.done = True
                if self.agent.has_gold:
                    reward += 1000
                    info["escaped_with_gold"] = True

        self.score += reward
        return self.perceive(), reward, self.done, info

    def _wumpus_in_line_of_fire(self) -> bool:
        current = self.agent.position.moved(self.agent.direction)
        while self._inside(current):
            if self.wumpus_alive and current == self.wumpus_position:
                return True
            current = current.moved(self.agent.direction)
        return False

    def is_done(self) -> bool:
        return self.done

    def snapshot(self) -> WorldSnapshot:
        return WorldSnapshot(
            agent_position=self.agent.position,
            agent_direction=self.agent.direction,
            has_arrow=self.agent.has_arrow,
            has_gold=self.agent.has_gold,
            alive=self.agent.alive,
            score=self.score,
            done=self.done,
            visited_squares=set(self.visited_squares),
            wumpus_alive=self.wumpus_alive,
            wumpus_position=self.wumpus_position,
            gold_position=self.gold_position,
            pits=set(self.pits),
        )

    def render(self, reveal: bool = False) -> str:
        return render_snapshot(self.snapshot(), self.perceive(), reveal)

    def __deepcopy__(self, memo: dict) -> "WumpusWorld":
        new = self.__class__.__new__(self.__class__)
        memo[id(self)] = new
        for key, value in self.__dict__.items():
            setattr(new, key, deepcopy(value, memo))
        return new
