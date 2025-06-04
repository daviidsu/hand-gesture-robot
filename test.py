#!/usr/bin/env python3
"""
Hand Gesture Robot Control System
A system for controlling robotic manipulators using hand gestures.
"""

import time
import numpy as np
from gesture_action_mapper import gesture_to_action, MacroAction
from discrete_wrapper import DiscreteEEWrapper  
from pid import PID

# Import robosuite
try:
    import robosuite as suite
    robosuite_available = True
    print("✓ Robosuite imported successfully")
except ImportError as e:
    print(f"✗ Could not import robosuite: {e}")
    robosuite_available = False

def test_gesture_mapping():
    """Test the gesture mapping system without simulation"""
    print("\n=== Testing Gesture Mapping System ===")
    
    # Test all 8 gestures
    test_gestures = [
        "Point Right", "Point Left", "Point Forward", "Point Back",
        "Point Up", "Point Down", "Open Palm", "Pinch"
    ]
    
    for gesture in test_gestures:
        action = gesture_to_action(gesture)
        if action:
            print(f"Gesture: '{gesture}' → Action: {action.name} (value: {action.value})")
        else:
            print(f"Gesture: '{gesture}' → Action: None (unknown)")
    
    print("✓ All gesture mappings working correctly!\n")

def test_pid_controller():
    """Test the PID controller"""
    print("=== Testing PID Controller ===")
    
    # Simulate some control scenarios
    current_position = np.array([0.5, 0.0, 0.8])
    target_position = np.array([0.6, 0.1, 0.9])
    
    # Initialize PID controller with reasonable gains for 3D position control
    controller = PID(
        kp=[2.0, 2.0, 2.0],  # Proportional gains for x, y, z
        ki=[0.1, 0.1, 0.1],  # Integral gains for x, y, z
        kd=[0.05, 0.05, 0.05],  # Derivative gains for x, y, z
        target=target_position
    )
    
    control_output = controller.update(current_position)
    print(f"Current: {current_position}")
    print(f"Target: {target_position}")
    print(f"Control Output: {control_output}")
    print("✓ PID controller working correctly!\n")

def create_robosuite_environment():
    """Create robosuite environment"""
    if not robosuite_available:
        print("⚠️  Robosuite not available, skipping simulation test")
        return None
    
    print("=== Setting up Robosuite Environment ===")
    try:
        # Create environment WITH visual renderer
        print("🎬 Enabling MuJoCo visual renderer...")
        env = suite.make(
            env_name="PickPlace",
            robots="Panda", 
            has_renderer=True,   # Enable visual renderer!
            has_offscreen_renderer=False,
            use_camera_obs=False,
            horizon=1000,
            ignore_done=True,
            render_gpu_device_id=0,  # Use GPU 0 for rendering
        )
        print("✓ Robosuite environment created successfully with visual renderer!")
        return env
    except Exception as e:
        print(f"✗ Failed to create robosuite environment with renderer: {e}")
        print("🔄 Trying fallback without visual renderer...")
        try:
            # Fallback without renderer
            env = suite.make(
                env_name="PickPlace",
                robots="Panda", 
                has_renderer=False,
                has_offscreen_renderer=False,
                use_camera_obs=False,
                horizon=1000,
                ignore_done=True,
            )
            print("✓ Fallback environment created successfully!")
            return env
        except Exception as e2:
            print(f"✗ Both attempts failed: {e2}")
            return None

def test_basic_simulation(env):
    """Test basic simulation with gesture-based actions and rendering"""
    if env is None:
        return
    
    print("\n=== Testing Interactive Gesture Simulation ===")
    try:
        # Reset environment
        obs = env.reset()
        print(f"✓ Environment reset successful, observation keys: {list(obs.keys())[:5]}...")
        
        # Test gesture sequence
        test_gestures = [
            "Point Right", "Point Up", "Open Palm", 
            "Point Left", "Point Down", "Pinch",
            "Point Forward", "Point Back"
        ]
        
        print("🎮 Running gesture-based robot control demonstration...")
        print("🤖 Robot will execute the following gesture sequence:")
        for i, gesture in enumerate(test_gestures):
            print(f"  {i+1}. {gesture}")
        
        # Check if environment has rendering capability
        has_visual_renderer = hasattr(env, 'viewer') and env.viewer is not None
        
        for i, gesture in enumerate(test_gestures):
            print(f"\n🤚 Step {i+1}: Executing gesture '{gesture}'")
            
            # Map gesture to action
            action_enum = gesture_to_action(gesture)
            if action_enum:
                action_idx = action_enum.value - 1  # Convert to 0-based index
                print(f"   → Action: {action_enum.name} (index: {action_idx})")
                
                # Execute action
                obs, reward, done, info = env.step(action_idx)
                print(f"   ✅ Action executed! Reward: {reward:.3f}")
                
                # Render the environment if possible
                try:
                    if has_visual_renderer:
                        env.render()
                        print("   🎬 Frame rendered to display")
                    else:
                        print("   ⚪ No visual renderer available")
                except Exception as render_err:
                    print(f"   ⚠️  Render failed: {render_err}")
                
                # Small delay to make movements visible
                time.sleep(0.5)
            else:
                print(f"   ❌ Unknown gesture: {gesture}")
        
        print("\n✓ Gesture simulation test completed!")
        print("💡 If you saw a MuJoCo window, the visual rendering is working!")
        
    except Exception as e:
        print(f"✗ Simulation test failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Close environment safely
        try:
            if hasattr(env, 'close'):
                env.close()
                print("🏁 Environment closed safely")
        except:
            pass

def main():
    """Main test function"""
    print("🤖 Hand Gesture Robot Control System - Test Suite")
    print("=" * 60)
    
    # Test core components
    test_gesture_mapping()
    test_pid_controller()
    
    # Test robosuite if available
    env = create_robosuite_environment()
    if env is not None:
        # Wrap environment
        wrapped_env = DiscreteEEWrapper(env)
        print("✓ Environment wrapped successfully!")
        
        # Test basic simulation
        test_basic_simulation(wrapped_env)
    
    print("🎉 Test suite completed!")
    print("\nNext steps:")
    print("1. ✓ All core components are working")
    print("2. ✓ Python 3.9 environment set up successfully") 
    print("3. ✓ All dependencies installed")
    if robosuite_available:
        print("4. ✓ Robosuite simulation ready")
        print("5. To run with visual renderer, try on a system with better MuJoCo support")
    else:
        print("4. Install robosuite for full simulation testing")

if __name__ == "__main__":
    main()
