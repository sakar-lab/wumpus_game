from __future__ import annotations

from enum import Enum


class Action(Enum):
    FORWARD = "FORWARD"
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    GRAB = "GRAB"
    SHOOT = "SHOOT"
    CLIMB = "CLIMB"

