from __future__ import annotations

from collections import deque

from wumpus_world.core.actions import Action
from wumpus_world.core.models import Direction, Position


def find_route(
    start: Position,
    goal: Position,
    safe_squares: set[Position],
    grid_size: int,
) -> list[Position] | None:
    if start == goal:
        return [start]
    if start not in safe_squares or goal not in safe_squares:
        return None
    frontier = deque([(start, [start])])
    seen = {start}
    while frontier:
        current, route = frontier.popleft()
        for neighbor in sorted(current.neighbors(grid_size)):
            if neighbor in seen or neighbor not in safe_squares:
                continue
            if neighbor == goal:
                return route + [neighbor]
            seen.add(neighbor)
            frontier.append((neighbor, route + [neighbor]))
    return None


def _direction_between(start: Position, end: Position) -> Direction:
    dx = end.x - start.x
    dy = end.y - start.y
    if dx == 1:
        return Direction.EAST
    if dx == -1:
        return Direction.WEST
    if dy == 1:
        return Direction.NORTH
    if dy == -1:
        return Direction.SOUTH
    raise ValueError(f"Positions are not adjacent: {start} -> {end}")


def actions_for_route(
    start_position: Position,
    start_direction: Direction,
    route: list[Position],
) -> list[Action]:
    actions: list[Action] = []
    direction = start_direction
    current = start_position
    for next_pos in route[1:]:
        desired = _direction_between(current, next_pos)
        while direction != desired:
            if direction.turn_right() == desired:
                actions.append(Action.TURN_RIGHT)
                direction = direction.turn_right()
            else:
                actions.append(Action.TURN_LEFT)
                direction = direction.turn_left()
        actions.append(Action.FORWARD)
        current = next_pos
    return actions

