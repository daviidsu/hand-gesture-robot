# hand_gesture_robot/main_sim.py
import robosuite as suite
from robosuite.controllers.factory import controller_factory
from robosuite.wrappers import GymWrapper
import numpy as np
import keyboard  # pip install keyboard  (for quick teleop test)

from gesture_action_mapper import gesture_to_action, MacroAction
from discrete_wrapper import DiscreteEEWrapper
from pid_cartesian import CartesianPID

# -------------------------------------------------------------
# 1) Create the task with an OSC_POSITION controller
controller_config = controller_factory("OSC_POSITION")  # default gains OK
env = suite.make(
    env_name      ="Lift",
    robots        ="Panda",
    controller_configs=controller_config,
    has_renderer  =True,
    use_camera_obs=False,
)
env = GymWrapper(env)        # regular gym-style step
env = DiscreteEEWrapper(env) # our discrete macro wrapper

pid = CartesianPID()
obs = env.reset()
eef_xyz = obs["robot0_eef_pos"]  # starting point
target_xyz = eef_xyz.copy()

print("Controls: arrow keys = X/Y, r/f = Z, space = open/close, q = quit")

while True:
    # 2) Read keyboard key → faux gesture label
    key_label = None
    if keyboard.is_pressed("right"):  key_label = "Point Right"
    if keyboard.is_pressed("left"):   key_label = "Point Left"
    if keyboard.is_pressed("up"):     key_label = "Point Forward"
    if keyboard.is_pressed("down"):   key_label = "Point Back"
    if keyboard.is_pressed("r"):      key_label = "Point Up"
    if keyboard.is_pressed("f"):      key_label = "Point Down"
    if keyboard.is_pressed("space"):  key_label = "Open Palm"
    if keyboard.is_pressed("q"):      break

    if key_label:
        macro = gesture_to_action(key_label)
        if macro is not None:
            env_action = env.action(macro.value - 1)  # map enum → int index
            # For move actions, update target_xyz so PID smooths it
            if macro != MacroAction.TOGGLE_GRIPPER:
                dxyz = env_action[:3]
                target_xyz += dxyz
        else:
            print("Unknown gesture", key_label)

    # 3) Run PID each sim step
    eef_xyz = obs["robot0_eef_pos"]
    delta = pid.step(target_xyz, eef_xyz)
    grip_cmd = env_action[3] if 'env_action' in locals() else -1.0
    action = np.concatenate([delta, [grip_cmd]])

    obs, reward, done, info = env.step(action)
    env.render()
    if done:
        obs = env.reset()
        pid.reset()
        target_xyz = obs["robot0_eef_pos"]
