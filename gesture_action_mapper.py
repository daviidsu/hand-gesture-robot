# hand_gesture_robot/gesture_action_mapper.py
from enum import IntEnum, auto
from typing import Union

class MacroAction(IntEnum):
    MOVE_POS_X = auto(); MOVE_NEG_X = auto()
    MOVE_POS_Y = auto(); MOVE_NEG_Y = auto()
    MOVE_POS_Z = auto(); MOVE_NEG_Z = auto()
    TOGGLE_GRIPPER = auto()

# Hard-coded mapping (9 gestures → the 7 macro actions you listed)
GESTURE_MAP = {
    "Point Right":  MacroAction.MOVE_POS_X,
    "Point Left":   MacroAction.MOVE_NEG_X,
    "Point Forward":MacroAction.MOVE_POS_Y,
    "Point Back":   MacroAction.MOVE_NEG_Y,
    "Point Up":     MacroAction.MOVE_POS_Z,
    "Point Down":   MacroAction.MOVE_NEG_Z,
    "Open Palm":    MacroAction.TOGGLE_GRIPPER,
    "Pinch":        MacroAction.TOGGLE_GRIPPER,          # close
    # rotations could be added later
}

def gesture_to_action(label: str) -> Union[MacroAction, None]:
    """Return MacroAction or None if unknown label."""
    return GESTURE_MAP.get(label)
