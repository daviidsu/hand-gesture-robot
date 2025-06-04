# Hand Gesture Robot Control System

A sophisticated system for controlling robotic manipulators using hand gestures, built with Python, MuJoCo, and Robosuite.

## 🎯 Project Overview

This system maps 8 hand gestures to robot actions:
- **Point Right/Left** → Move robot arm along X-axis
- **Point Forward/Back** → Move robot arm along Y-axis  
- **Point Up/Down** → Move robot arm along Z-axis
- **Open Palm/Pinch** → Toggle gripper open/close

## 🚀 Quick Start Guide

### Prerequisites
- macOS (tested on Apple Silicon)
- Miniconda3 installed
- Git repository cloned

### Step-by-Step Setup

#### 1. Create Python 3.9 Environment
```bash
# Create new conda environment with Python 3.9
conda create -n robot_control python=3.9 -y

# Activate the environment
conda activate robot_control

# Set PATH to prioritize conda environment (important for Apple Silicon compatibility)
export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"

# Verify Python version
python --version  # Should show Python 3.9.21
```

#### 2. Install Core Dependencies
```bash
# Install NumPy first (works much better with Python 3.9)
pip install numpy

# Install MuJoCo 3.3.2
pip install mujoco

# Install Robosuite with all dependencies
pip install robosuite

# Install additional required packages
pip install gym h5py gymnasium mujoco-py
```

#### 3. Navigate to Project Directory
```bash
cd /path/to/your/188project
```

#### 4. Test the System

**⚠️ Important: Use `mjpython` instead of `python` on macOS for visual rendering**

```bash
# Set environment variables
export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"
conda activate robot_control

# Run with MuJoCo visual renderer
mjpython test.py
```

## 📜 Complete Command History

Here are all the exact commands we used during our setup and troubleshooting process:

### Initial Python Version Check
```bash
# Check current Python version (was 3.6.15)
python --version

# Check available pyenv versions
pyenv install --list | grep "3\.[89]"

# Install Python 3.9.20 with pyenv
pyenv install 3.9.20

# Set local Python version
pyenv local 3.9.20

# Deactivate conda environments
conda deactivate
conda deactivate
conda deactivate
```

### Create New Conda Environment
```bash
# Create Python 3.9 environment
conda create -n robot_control python=3.9 -y

# Activate environment
conda activate robot_control

# Override PATH for Apple Silicon compatibility
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH"

# Verify Python version
python --version  # Now shows Python 3.9.21
```

### Install Dependencies (Step by Step)
```bash
# Install NumPy first (critical for Apple Silicon)
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install numpy

# Install MuJoCo
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install mujoco

# Install Robosuite
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install robosuite

# Install additional packages as needed
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install keyboard
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install gym
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install h5py
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install mujoco-py gymnasium
```

### Testing Process
```bash
# First test attempt (failed with segmentation fault)
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && python test.py

# Fixed import issues in code files, then tried again
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && python test.py

# Final successful test with MuJoCo visual renderer
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && mjpython test.py
```

### Verification Commands
```bash
# Check installed packages
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip list | grep -i mujoco

# Test MuJoCo imports
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && python -c "import mujoco; print('✓ MuJoCo import successful'); print(f'MuJoCo version: {mujoco.__version__}')"

# Check mjpython availability
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && which mjpython
```

### Troubleshooting Commands We Used

#### Problem: Python 3.6 compatibility issues
```bash
# Solution: Create new environment with Python 3.9
conda create -n robot_control python=3.9 -y
```

#### Problem: NumPy installation failed on Apple Silicon
```bash
# Solution: Use Python 3.9 instead of 3.6
export PATH="/Users/unknown1/miniconda3/envs/robot_control/bin:$PATH" && pip install numpy
```

#### Problem: MuJoCo segmentation fault with visual renderer
```bash
# Solution: Use mjpython instead of python on macOS
mjpython test.py  # ✅ This worked!
python test.py    # ❌ This failed
```

#### Problem: Import errors during testing
```bash
# Fixed missing gym
pip install gym

# Fixed missing h5py  
pip install h5py

# Fixed import errors in discrete_wrapper.py (removed unused imports)
# Fixed PID controller parameters in test.py
```

### Code Fixes Applied

#### Fixed discrete_wrapper.py imports:
```python
# Before (caused import error):
from robosuite.wrappers import GymWrapper, visualize_policy

# After (working):
from robosuite.wrappers import GymWrapper
```

#### Fixed discrete_wrapper.py action dimension:
```python
# Added debug output to understand action space
print(f"🔍 Original environment action dimension: {env.action_dim}")

# Fixed action array size
act = np.zeros(self.env.action_dim)  # Use environment's action dimension

# Added step method override
def step(self, action_idx):
    continuous_action = self.action(action_idx)
    return self.env.step(continuous_action)
```

#### Fixed test.py PID controller:
```python
# Before (missing parameters):
controller = PID()

# After (with required parameters):
controller = PID(
    kp=[2.0, 2.0, 2.0],
    ki=[0.1, 0.1, 0.1], 
    kd=[0.05, 0.05, 0.05],
    target=target_position
)

# Fixed method name
control_output = controller.update(current_position)  # was .step()
```

### Final Working Commands
```bash
# Environment setup (run once)
conda create -n robot_control python=3.9 -y
conda activate robot_control
export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"
pip install numpy mujoco robosuite gym h5py gymnasium mujoco-py

# Running the simulation (run every time)
cd /path/to/your/188project
export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"
conda activate robot_control
mjpython test.py
```

## 🎬 Expected Output

When you run `mjpython test.py`, you should see:

1. **Console Output:**
```
🤖 Hand Gesture Robot Control System - Test Suite
============================================================

=== Testing Gesture Mapping System ===
Gesture: 'Point Right' → Action: MOVE_POS_X (value: 1)
Gesture: 'Point Left' → Action: MOVE_NEG_X (value: 2)
...
✓ All gesture mappings working correctly!

=== Testing PID Controller ===
Current: [0.5 0.  0.8]
Target: [0.6 0.1 0.9]
Control Output: [0.4502 0.4502 0.4502]
✓ PID controller working correctly!

=== Setting up Robosuite Environment ===
🎬 Enabling MuJoCo visual renderer...
✓ Robosuite environment created successfully with visual renderer!

=== Testing Interactive Gesture Simulation ===
🎮 Running gesture-based robot control demonstration...
🤚 Step 1: Executing gesture 'Point Right'
   → Action: MOVE_POS_X (index: 0)
   ✅ Action executed! Reward: 0.000
   🎬 Frame rendered to display
...
```

2. **MuJoCo Window:**
   - Opens automatically showing the robot simulation
   - 3D visualization of Panda robot arm
   - Pick-and-place environment with objects
   - Real-time robot movements as gestures execute

## 📁 Project Structure

```
188project/
├── test.py                     # Main test script with visual demo
├── gesture_action_mapper.py    # Maps gestures to robot actions
├── discrete_wrapper.py         # Converts discrete actions to continuous
├── pid.py                     # PID controller for smooth movements
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🎮 Gesture Actions

| Gesture | Robot Action | Action Vector |
|---------|-------------|---------------|
| Point Right | Move +X | `[0.05, 0, 0, 0, 0, 0, gripper]` |
| Point Left | Move -X | `[-0.05, 0, 0, 0, 0, 0, gripper]` |
| Point Forward | Move +Y | `[0, 0.05, 0, 0, 0, 0, gripper]` |
| Point Back | Move -Y | `[0, -0.05, 0, 0, 0, 0, gripper]` |
| Point Up | Move +Z | `[0, 0, 0.05, 0, 0, 0, gripper]` |
| Point Down | Move -Z | `[0, 0, -0.05, 0, 0, 0, gripper]` |
| Open Palm | Open Gripper | `[0, 0, 0, 0, 0, 0, 1]` |
| Pinch | Close Gripper | `[0, 0, 0, 0, 0, 0, -1]` |

## 🛠 Architecture

### Core Components

1. **Gesture Action Mapper** (`gesture_action_mapper.py`)
   - Maps string gestures to enum actions
   - 8 gestures → 7 robot macro actions

2. **Discrete Wrapper** (`discrete_wrapper.py`)
   - Converts discrete action indices to continuous action vectors
   - Handles 7D action space: `[dx, dy, dz, droll, dpitch, dyaw, gripper]`

3. **PID Controller** (`pid.py`)
   - Smooth position control with configurable gains
   - 3D position targeting with error minimization

4. **Test Suite** (`test.py`)
   - Comprehensive testing of all components
   - Visual demonstration with MuJoCo renderer

## 🔧 Troubleshooting

### Common Issues

1. **Python Version Conflicts**
   ```bash
   # Always set PATH to prioritize conda environment
   export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"
   ```

2. **MuJoCo Not Rendering on macOS**
   ```bash
   # Use mjpython instead of python
   mjpython test.py  # ✅ Correct
   python test.py    # ❌ Will fail on macOS
   ```

3. **Import Errors**
   ```bash
   # Make sure all dependencies are installed
   pip install numpy mujoco robosuite gym h5py gymnasium
   ```

4. **Segmentation Faults**
   - Use Python 3.9+ (not 3.6)
   - Ensure proper conda environment activation

### Environment Variables
```bash
# Add to your ~/.zshrc or ~/.bashrc for persistent setup
export PATH="/Users/$USER/miniconda3/envs/robot_control/bin:$PATH"
alias mjtest="conda activate robot_control && mjpython test.py"
```

## 🎯 Performance Results

**✅ All Tests Passing:**
- Gesture Mapping: 100% functional (8/8 gestures)
- PID Controller: Working with reasonable gains
- MuJoCo Simulation: Visual rendering successful
- Robot Actions: All movements and gripper control working
- Environment: Python 3.9 + MuJoCo 3.3.2 + Robosuite 1.5.1

## 🚀 Next Steps

1. **Add Real Hand Gesture Recognition**
   - Integrate computer vision (OpenCV + MediaPipe)
   - Real-time gesture detection from camera feed

2. **Expand Gesture Set**
   - Add rotation gestures (thumb up/down, etc.)
   - Fine-grained control gestures

3. **Improve Control**
   - Tune PID parameters for smoother movements
   - Add velocity and acceleration limits

4. **Deploy to Real Robot**
   - Test with physical Panda robot
   - Add safety constraints and emergency stops

## 📦 Dependencies

**Core Requirements:**
- Python 3.9+
- numpy 2.0.2
- mujoco 3.3.2
- robosuite 1.5.1
- gym 0.26.2
- h5py 3.13.0

**Full dependency list in `requirements.txt`**

## 📝 License

This project is part of a robotics research initiative. Please refer to individual package licenses for MuJoCo, Robosuite, and other dependencies.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch
3. Test with `mjpython test.py`
4. Submit a pull request

---

**🎉 Successfully tested on:**
- macOS 14.5.0 (Apple Silicon)
- Python 3.9.21
- MuJoCo 3.3.2
- Robosuite 1.5.1

**Last updated:** January 2025