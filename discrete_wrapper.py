# hand_gesture_robot/discrete_wrapper.py
import gym
import numpy as np
from robosuite.wrappers import GymWrapper
from gesture_action_mapper import MacroAction

_DELTA = 0.05       # 5 cm Cartesian bump per macro action
_OPEN_CLOSE = 1.0   # gripper command (+1 close, -1 open)

class DiscreteEEWrapper(gym.Wrapper):
    """
    Converts a 7-way discrete macro action into OSC_POSITION deltas.
    Assumes env.action_space is 7-D for Panda robot.
    """

    def __init__(self, env):
        super().__init__(env)
        self.action_space = gym.spaces.Discrete(len(MacroAction))
        self._grip_closed = False  # track latch state
        
        # Debug: Print the actual action dimension
        print(f"🔍 Original environment action dimension: {env.action_dim}")
        if hasattr(env, 'action_spec'):
            print(f"🔍 Original action spec: {env.action_spec}")
        print(f"🔍 Environment type: {type(env)}")

    def action(self, a_idx):
        """Convert discrete action index to continuous action array"""
        # Use the actual action dimension from the environment
        act = np.zeros(self.env.action_dim)  # Use environment's action dimension
        m = MacroAction(a_idx + 1)  # IntEnum starts at 1
        
        # For 7D action space, typically: [dx, dy, dz, droll, dpitch, dyaw, gripper]
        if m == MacroAction.MOVE_POS_X: act[0] = +_DELTA
        if m == MacroAction.MOVE_NEG_X: act[0] = -_DELTA
        if m == MacroAction.MOVE_POS_Y: act[1] = +_DELTA
        if m == MacroAction.MOVE_NEG_Y: act[1] = -_DELTA
        if m == MacroAction.MOVE_POS_Z: act[2] = +_DELTA
        if m == MacroAction.MOVE_NEG_Z: act[2] = -_DELTA
        if m == MacroAction.TOGGLE_GRIPPER:
            self._grip_closed = not self._grip_closed
        
        # Set gripper action (usually the last dimension)
        act[-1] = _OPEN_CLOSE if self._grip_closed else -_OPEN_CLOSE
        
        print(f"🎯 Converted action {a_idx} -> {act}")
        return act

    def step(self, action_idx):
        """Override step method to convert discrete action to continuous"""
        # Convert discrete action index to continuous action array
        continuous_action = self.action(action_idx)
        # Call parent environment's step with continuous action
        return self.env.step(continuous_action)
