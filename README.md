# Wumpus World

A Python/Tkinter implementation of Wumpus World with a cave-themed play GUI, a debug/inspector GUI, and explainable knowledge-based agents.

The project includes a playable 4x4 Wumpus cave, generated visual assets, manual keyboard controls, bot modes, a move timeline, a propositional `KnowledgeBase`, NLTK-backed truth-table entailment, and cautious/risky logic agents.

## Features

- Board-first play GUI with cave art, walls, sprites, breeze/stench overlays, and an Esc pause menu.
- Debug GUI with world reveal, timeline controls, game state, and detailed reasoning traces.
- Manual play with WASD/arrow-key grid movement.
- Bot modes: `LogicAgent`, `RiskyLogicAgent`, and `RandomAgent`.
- Knowledge-based inference using Wumpus axioms and `tt_entails`.
- Persistent visited-square percept information.
- Reproducible worlds via seeded `WorldConfig`.
- Test suite covering world rules, percepts, scoring, logic, KB entailment, agents, and timelines.

## Screens

The default app opens the play GUI. It is meant for playing the game.

The debug GUI is for inspecting decisions, watching the timeline, revealing the world, and debugging agent reasoning.

## Installation

Python 3.10+ is required. Tkinter is included with most desktop Python installations.

Using `uv`:

```bash
uv sync --extra dev
```

Using `pip`:

```bash
python -m pip install -e ".[dev]"
```

## Running

Play GUI:

```bash
python main.py
```

or:

```bash
python -m wumpus_world.main
```

If installed as a package:

```bash
wumpus-world
```

Debug GUI:

```bash
wumpus-world-debug
```

or:

```bash
wumpus_world_debug
```

## Controls

Manual mode:

- `W` / Up: move north
- `A` / Left: move west
- `S` / Down: move south
- `D` / Right: move east
- `G`: grab gold
- Space / `F`: shoot arrow
- `E` / `C`: climb out at `[1,1]`
- Esc: pause menu

Bot mode:

- Space: run/pause bot
- `W`, `D`, Up, Right: move bot timeline forward
- `A`, `S`, Left, Down: move bot timeline backward
- Esc: pause menu
- Pause menu: `Show Map` / `Hide Map` is available for bot modes

## Game Rules

The cave is a 4x4 grid. `[1,1]` is the bottom-left square and `[4,4]` is the top-right square.

The agent starts at `[1,1]`, facing east, alive, holding one arrow, and carrying no gold.

Actions:

```python
FORWARD
TURN_LEFT
TURN_RIGHT
GRAB
SHOOT
CLIMB
```

Scoring:

- `-1` per action
- additional `-10` for shooting
- `-1000` for death
- `+1000` for climbing out at `[1,1]` with gold

Percepts:

```python
[stench, breeze, glitter, bump, scream]
```

`bump` and `scream` are one-turn percept events.

## Agents

### LogicAgent

The cautious logic agent tracks its estimated position, direction, visited squares, safe squares, unsafe squares, and percept history. It tells facts to a `KnowledgeBase`, uses Wumpus axioms, and plans routes through squares proven safe.

If no proven-safe frontier remains, it retreats to `[1,1]` and climbs out empty handed.

### RiskyLogicAgent

The risky logic agent uses the same inference system, but when no proven-safe frontier is available it chooses an unknown frontier with the lowest estimated risk.

Risk is based on local evidence:

- more adjacent breezy visited squares means higher pit risk
- more adjacent stench visited squares means higher Wumpus risk
- clear adjacent percepts reduce risk

### RandomAgent

Chooses randomly from available Wumpus actions. Useful as a baseline.

## Logic System

The logic package provides:

- expression classes: `Symbol`, `Not`, `And`, `Or`, `Implies`, `Biconditional`
- symbol helpers for Wumpus facts
- Wumpus axiom generators
- `KnowledgeBase`
- `tt_entails`

The implementation uses NLTK logic expressions for parsing/evaluation while preserving a small project-friendly expression API.

Truth-table entailment is exponential, so the GUI keeps inference scoped to local bot decisions.

## Project Structure

```text
wumpus_world/
  agents/        Agent interfaces and bot implementations
  assets/        Generated PNG assets used by the GUI
  core/          World model, rules, actions, snapshots, controller
  gui/           Play GUI, debug GUI, board rendering, panels
  logic/         Propositional logic, KB, entailment, Wumpus axioms
tests/           Pytest suite
main.py          Convenience launcher for the play GUI
```

## Testing

Using `uv`:

```bash
uv run --extra dev python -m pytest
```

Using an installed environment:

```bash
python -m pytest
```

Byte-compile check:

```bash
python -m compileall wumpus_world
```

## Custom Agents

Create a class implementing `Agent`:

```python
from wumpus_world.agents.base_agent import Agent, AgentDecision, DecisionTrace
from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Position


class MyAgent(Agent):
    def reset(self, grid_size: int) -> None:
        self.grid_size = grid_size

    def decide(self, percept):
        trace = DecisionTrace(
            step_index=1,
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
            selected_reason="Example agent always turns right.",
            planned_route=[],
            planned_actions=[],
        )
        return AgentDecision(action=Action.TURN_RIGHT, trace=trace)

    def observe_result(self, action, percept_after, reward_delta, done, info):
        pass
```

For full debug output, return a populated `DecisionTrace` from `decide()`.

## Notes

This is an educational implementation, not a perfect Wumpus solver. The logic agents are intentionally explainable and conservative about inference scope so the GUI remains responsive.
