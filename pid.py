import numpy as np

class PID:
    def __init__(self, kp, ki, kd, target):
        """
        Initialize a variable-dimension PID controller.

        Args:
            kp (float or list): Proportional gain(s) per axis (or scalar).
            ki (float or list): Integral gain(s) per axis (or scalar).
            kd (float or list): Derivative gain(s) per axis (or scalar).
            target (tuple or array): Target position of any dimension.
        """
        self.kp = np.array(kp, dtype=float)
        self.ki = np.array(ki, dtype=float)
        self.kd = np.array(kd, dtype=float)
        self.target = np.array(target, dtype=float)

        self.integral = np.zeros_like(self.target)
        self.prev_error = np.zeros_like(self.target)
        self.last_error_magnitude = 0.0

    def reset(self, target=None):
        """
        Reset the internal state of the PID controller.

        Args:
            target (optional): New target to reset to.
        """
        self.integral = np.zeros_like(self.target)
        self.prev_error = np.zeros_like(self.target)
        self.last_error_magnitude = 0.0
        if target is not None:
            self.target = np.array(target, dtype=float)

    def get_error(self):
        """
        Returns:
            float: Magnitude of the last error vector.
        """
        return self.last_error_magnitude

    def update(self, current_pos, dt=0.02):
        """
        Compute the PID control signal.

        Args:
            current_pos (array-like): Current position of the system.
            dt (float): Time step since last update.

        Returns:
            np.ndarray: PID control signal.
        """
        current_pos = np.array(current_pos, dtype=float)
        error = self.target - current_pos
        self.last_error_magnitude = np.linalg.norm(error)

        self.integral += error * dt
        derivative = (error - self.prev_error) / dt if dt > 0 else np.zeros_like(error)
        self.prev_error = error

        p_term = self.kp * error
        i_term = self.ki * self.integral
        d_term = self.kd * derivative

        return p_term + i_term + d_term

    def step(self, target, current_pos, dt=0.02):
        """
        Alias for update with target update capability.
        
        Args:
            target (array-like): Target position.
            current_pos (array-like): Current position of the system.
            dt (float): Time step since last update.

        Returns:
            np.ndarray: PID control signal.
        """
        self.target = np.array(target, dtype=float)
        return self.update(current_pos, dt)


class CartesianPID:
    """
    A specialized PID controller for 3D Cartesian space control.
    Uses reasonable default gains for robotic end-effector control.
    """
    
    def __init__(self, kp=2.0, ki=0.1, kd=0.05, max_output=0.1):
        """
        Initialize CartesianPID with default gains suitable for robot control.
        
        Args:
            kp (float or array): Proportional gain (default: 2.0)
            ki (float or array): Integral gain (default: 0.1) 
            kd (float or array): Derivative gain (default: 0.05)
            max_output (float): Maximum output magnitude for safety (default: 0.1m)
        """
        # Initialize with dummy target, will be set in first step call
        dummy_target = np.zeros(3)
        self.pid = PID(kp, ki, kd, dummy_target)
        self.max_output = max_output
        
    def step(self, target, current_pos, dt=0.02):
        """
        Compute PID control output for Cartesian position control.
        
        Args:
            target (array-like): Target XYZ position [x, y, z]
            current_pos (array-like): Current XYZ position [x, y, z] 
            dt (float): Time step since last update
            
        Returns:
            np.ndarray: Control output [dx, dy, dz] clamped to max_output
        """
        output = self.pid.step(target, current_pos, dt)
        
        # Clamp output magnitude for safety
        output_mag = np.linalg.norm(output)
        if output_mag > self.max_output:
            output = output * (self.max_output / output_mag)
            
        return output
    
    def reset(self, target=None):
        """Reset the PID internal state."""
        self.pid.reset(target)
        
    def get_error(self):
        """Get the current position error magnitude."""
        return self.pid.get_error() 