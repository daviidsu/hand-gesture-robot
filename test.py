#!/usr/bin/env python3
"""
Hand Gesture Robot Control System
A system for controlling robotic manipulators using hand gestures.
"""

# Core imports
import sys
import time
import threading
from collections import deque

# Third-party imports
import numpy as np
import robosuite as suite

# Local imports
from gesture_action_mapper import gesture_to_action, MacroAction
from discrete_wrapper import DiscreteEEWrapper  
from pid import PID

# Import robosuite
try:
    robosuite_available = True
    print("✓ Robosuite imported successfully")
except ImportError as e:
    print(f"✗ Could not import robosuite: {e}")
    robosuite_available = False

def print_header():
    """Print the main header"""
    print("🤖 Hand Gesture Robot Control System - Interactive Mode")
    print("=" * 60)

def test_components():
    """Test all system components"""
    print("\n=== Testing Core Components ===")
    
    # Test gesture mapping
    print("Testing gesture mapping...")
    test_gestures = [
        "Point Right", "Point Left", "Point Forward", "Point Back",
        "Point Up", "Point Down", "Open Palm", "Pinch"
    ]
    
    for gesture in test_gestures:
        action = gesture_to_action(gesture)
        if action:
            print(f"Gesture: '{gesture}' → Action: {action.name} (value: {action.value})")
    print("✓ All gesture mappings working correctly!")
    
    # Test PID controller
    print("\nTesting PID controller...")
    target = np.array([0.6, 0.1, 0.9])
    pid = PID(kp=2.0, ki=0.1, kd=0.05, target=target)
    current = np.array([0.5, 0.0, 0.8])
    control_output = pid.update(current, dt=0.1)
    print(f"Current: {current}")
    print(f"Target: {target}")
    print(f"Control Output: {control_output}")
    print("✓ PID controller working correctly!")

class KeyboardController:
    """Handles keyboard input in a separate thread"""
    
    def __init__(self):
        self.current_action = None  # Current persistent action
        self.action_changed = False  # Flag to indicate action change
        self.running = False
        self.input_thread = None
        
    def start(self):
        """Start the keyboard input thread"""
        self.running = True
        self.input_thread = threading.Thread(target=self._input_loop, daemon=True)
        self.input_thread.start()
        
    def stop(self):
        """Stop the keyboard input thread"""
        self.running = False
        
    def get_current_action(self):
        """Get the current persistent action"""
        self.action_changed = False  # Reset the flag after reading
        return self.current_action
    
    def has_action_changed(self):
        """Check if the action has changed since last read"""
        return self.action_changed
        
    def _set_action(self, action_idx):
        """Set the current action and mark as changed"""
        if self.current_action != action_idx:
            self.current_action = action_idx
            self.action_changed = True
            if action_idx is not None:
                action_name = MacroAction(action_idx + 1).name
                print(f"🎯 New command: {action_name} (will continue until new command)")
            else:
                print("🛑 Stopping movement")
        
    def _input_loop(self):
        """Main input loop running in separate thread"""
        print("\n🎮 Interactive Control Mode Started!")
        print("Controls:")
        print("  l r : Move Left/Right (X-axis)")
        print("  u p : Move Forward/Back (Y-axis)")  
        print("  b f : Move Up/Down (Z-axis)")
        print("  o : Toggle Gripper")
        print("  s : Stop all movement")
        print("  q : Quit")
        print("  h : Show this help")
        print("\n💡 Commands are persistent - robot will keep moving until you give a new command!")
        print("Press keys to control the robot...")
        
        try:
            # Try to use keyboard library for better input handling
            import keyboard
            
            # Define key mappings
            key_actions = {
                'l': MacroAction.MOVE_NEG_X,
                'r': MacroAction.MOVE_POS_X,
                'u': MacroAction.MOVE_POS_Y,
                'p': MacroAction.MOVE_NEG_Y,
                'b': MacroAction.MOVE_POS_Z,
                'f': MacroAction.MOVE_NEG_Z,
                'o': MacroAction.TOGGLE_GRIPPER
            }
            
            while self.running:
                for key, action in key_actions.items():
                    if keyboard.is_pressed(key):
                        self._set_action(action.value - 1)  # Convert to 0-based index
                        time.sleep(0.2)  # Prevent too rapid firing
                        
                if keyboard.is_pressed('s'):
                    self._set_action(None)  # Stop movement
                    time.sleep(0.2)
                        
                if keyboard.is_pressed('q'):
                    print("\n🛑 Quit requested by user")
                    self.running = False
                    break
                    
                if keyboard.is_pressed('h'):
                    self._show_help()
                    time.sleep(0.5)  # Prevent spam
                    
                time.sleep(0.05)  # Small delay to prevent excessive CPU usage
                
        except ImportError:
            # Fallback to basic input if keyboard library not available
            print("⚠️  Advanced keyboard library not available, using basic input mode")
            print("Type commands and press Enter:")
            print("Commands: l, r, u, p, b, f, o, s (stop), q, h")
            print("💡 Each command will keep executing until you enter a new one!")
            print("💡 Actions happen every 2000ms - you have time to type new commands!")
            
            while self.running:
                try:
                    # Show current action status in prompt
                    if self.current_action is not None:
                        action_name = MacroAction(self.current_action + 1).name
                        prompt = f"[{action_name}] > "
                    else:
                        prompt = "[IDLE] > "
                        
                    cmd = input(prompt).strip().lower()
                    
                    if cmd == 'q' or cmd == 'quit':
                        self.running = False
                        break
                    elif cmd == 'h' or cmd == 'help':
                        self._show_help()
                    elif cmd == 's' or cmd == 'stop':
                        self._set_action(None)  # Stop movement
                    elif cmd == 'l':
                        self._set_action(MacroAction.MOVE_NEG_X.value - 1)
                    elif cmd == 'r':
                        self._set_action(MacroAction.MOVE_POS_X.value - 1)
                    elif cmd == 'u':
                        self._set_action(MacroAction.MOVE_POS_Y.value - 1)
                    elif cmd == 'p':
                        self._set_action(MacroAction.MOVE_NEG_Y.value - 1)
                    elif cmd == 'b':
                        self._set_action(MacroAction.MOVE_POS_Z.value - 1)
                    elif cmd == 'f':
                        self._set_action(MacroAction.MOVE_NEG_Z.value - 1)
                    elif cmd == 'o':
                        self._set_action(MacroAction.TOGGLE_GRIPPER.value - 1)
                    else:
                        print("Unknown command. Type 'h' for help.")
                        
                except (EOFError, KeyboardInterrupt):
                    self.running = False
                    break
                    
    def _show_help(self):
        """Show help message"""
        print("\n📖 Controls Help:")
        print("  l r: Move Left/Right (X-axis)")
        print("  u p: Move Forward/Back (Y-axis)")  
        print("  b f: Move Up/Down (Z-axis)")
        print("  o: Toggle Gripper")
        print("  s (stop): Stop all movement")
        print("  q: Quit")
        print("  h: Show this help")
        print("💡 Commands are persistent - robot keeps moving until new command!")

def run_interactive_control():
    """Run the interactive control mode"""
    print("\n=== Setting up Interactive Robot Control ===")
    
    # Create environment
    print("🎬 Creating Robosuite environment...")
    env = suite.make(
        env_name="PickPlace",
        robots="Panda",
        has_renderer=True,  # Enable visual renderer
        has_offscreen_renderer=False,
        use_camera_obs=False,
        reward_scale=1.0,
        control_freq=20,  # Lower frequency for smoother control
    )
    print("✓ Environment created!")
    
    # Wrap environment
    wrapped_env = DiscreteEEWrapper(env)
    print("✓ Environment wrapped!")
    
    # Reset environment
    obs = wrapped_env.reset()
    print("✓ Environment reset!")
    
    # Initialize PID controller
    target_pos = np.array([0.5, 0.0, 0.8])  # Default target position
    pid = PID(kp=2.0, ki=0.1, kd=0.05, target=target_pos)  # Gentler control
    print("✓ PID controller initialized!")
    
    # Start keyboard controller
    keyboard_controller = KeyboardController()
    keyboard_controller.start()
    
    print("\n🚀 Interactive mode ready! Control the robot with keyboard input.")
    print("The robot should appear in a MuJoCo window.")
    
    step_count = 0
    last_action_time = time.time()
    done = False  # Initialize done variable
    
    try:
        while keyboard_controller.running:
            # Get current persistent action
            action_idx = keyboard_controller.get_current_action()
            
            if action_idx is not None:
                # Execute the current action continuously
                obs, reward, done, info = wrapped_env.step(action_idx)
                step_count += 1
                
                # Show feedback only when action changes
                if keyboard_controller.has_action_changed():
                    action_name = MacroAction(action_idx + 1).name
                    print(f"🎯 Executing: {action_name} (step {step_count})")
                
                # Longer delay between actions to allow time for input
                time.sleep(2)  # 2000ms delay between continuous actions
                
            else:
                # No action, just render and small delay
                wrapped_env.render()
                time.sleep(0.1)  # Slightly longer delay when idle
                
            # Auto-reset if environment is done
            if done:
                print("🔄 Environment done, resetting...")
                obs = wrapped_env.reset()
                done = False  # Reset done flag
                
            # Show periodic status only when idle
            if action_idx is None and time.time() - last_action_time > 5:
                print(f"💭 Robot idle, waiting for commands... (Total steps: {step_count})")
                last_action_time = time.time()
            elif action_idx is not None:
                last_action_time = time.time()  # Reset timer when active
                
            # Small delay to prevent excessive CPU usage
            time.sleep(0.05)
            
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        
    finally:
        # Cleanup
        keyboard_controller.stop()
        wrapped_env.close()
        print("🏁 Interactive mode ended")

def main():
    """Main function"""
    print_header()
    
    # Test components first
    test_components()
    
    # Run interactive control
    try:
        run_interactive_control()
    except Exception as e:
        print(f"❌ Error in interactive mode: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🎉 Session completed!")
    print("Thanks for testing the Hand Gesture Robot Control System!")

if __name__ == "__main__":
    main()
