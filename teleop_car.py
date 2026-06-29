#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
TurtleBot3 Arcade Keyboard Control Node (teleop_car.py)
Provides a car-game style control interface:
- Steering (angular) automatically returns to neutral (0) when Left/Right keys are released.
- Acceleration (linear) automatically returns to 0 when Forward/Backward keys are released.
- Spacebar acts as an emergency stop.
- Uses a sleek Tkinter GUI for focus and visual monitoring.
"""

import sys
import threading
import tkinter as tk
from tkinter import ttk

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# Speed limits
BURGER_MAX_LIN_VEL = 0.22
BURGER_MAX_ANG_VEL = 2.84

LIN_VEL_STEP = 0.01
ANG_VEL_STEP = 0.1

class TeleopCarNode(Node):
    def __init__(self):
        super().__init__('teleop_car')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.publish_velocity)
        
        # State variables
        self.target_linear_vel = 0.0
        self.target_angular_vel = 0.0
        
        self.max_linear_vel = 0.15
        self.max_angular_vel = 1.5
        
        self.emergency_stop = False
        
        # Tracking key states
        self.pressed_directions = set()
        self.get_logger().info("Teleop Car Node Initialized. GUI ready.")

    def publish_velocity(self):
        twist = Twist()
        
        if self.emergency_stop:
            self.target_linear_vel = 0.0
            self.target_angular_vel = 0.0
            
        twist.linear.x = self.target_linear_vel
        twist.angular.z = self.target_angular_vel
        self.publisher_.publish(twist)

    def update_velocity_targets(self):
        if self.emergency_stop:
            return
            
        # Determine linear target
        if 'forward' in self.pressed_directions and 'backward' not in self.pressed_directions:
            self.target_linear_vel = self.max_linear_vel
        elif 'backward' in self.pressed_directions and 'forward' not in self.pressed_directions:
            self.target_linear_vel = -self.max_linear_vel
        else:
            self.target_linear_vel = 0.0

        # Determine angular target
        if 'left' in self.pressed_directions and 'right' not in self.pressed_directions:
            self.target_angular_vel = self.max_angular_vel
        elif 'right' in self.pressed_directions and 'left' not in self.pressed_directions:
            self.target_angular_vel = -self.max_angular_vel
        else:
            self.target_angular_vel = 0.0

class TeleopGUI:
    def __init__(self, root, node):
        self.root = root
        self.node = node
        
        # Configure Root Window
        self.root.title("TurtleBot3 Arcade Controller")
        self.root.geometry("450x380")
        self.root.resizable(False, False)
        
        # Theme: Sleek Dark Mode (Catppuccin Mocha / Tokyo Night inspired)
        self.bg_color = "#1e1e2e"       # Dark Slate Blue
        self.fg_color = "#cdd6f4"       # Soft White
        self.accent_color = "#cba6f7"   # Pastel Purple
        self.green_color = "#a6e3a1"    # Green
        self.red_color = "#f38ba8"      # Light Red
        self.panel_bg = "#313244"       # Panel background
        
        self.root.configure(bg=self.bg_color)
        
        self.create_widgets()
        self.setup_bindings()
        
        # GUI Update Loop
        self.update_gui_elements()

    def create_widgets(self):
        # Header Title
        title_label = tk.Label(
            self.root, text="🕹️ TurtleBot3 ARCADE TELEOP",
            font=("Consolas", 16, "bold"), bg=self.bg_color, fg=self.accent_color
        )
        title_label.pack(pady=15)
        
        # Status Frame
        self.status_frame = tk.Frame(self.root, bg=self.panel_bg, bd=2, relief="flat", padx=10, pady=8)
        self.status_frame.pack(fill="x", padx=20)
        
        self.status_title = tk.Label(
            self.status_frame, text="STATUS:", font=("Consolas", 11, "bold"),
            bg=self.panel_bg, fg=self.fg_color
        )
        self.status_title.pack(side="left")
        
        self.status_val = tk.Label(
            self.status_frame, text="RUNNING", font=("Consolas", 11, "bold"),
            bg=self.panel_bg, fg=self.green_color
        )
        self.status_val.pack(side="left", padx=5)
        
        # Dashboard Frame
        self.dash_frame = tk.Frame(self.root, bg=self.bg_color)
        self.dash_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Linear Speed Gauge
        self.lin_label = tk.Label(
            self.dash_frame, text="Linear Speed:", font=("Consolas", 10),
            bg=self.bg_color, fg=self.fg_color
        )
        self.lin_label.grid(row=0, column=0, sticky="w", pady=5)
        
        self.lin_progressbar = ttk.Progressbar(self.dash_frame, length=180, mode="determinate")
        self.lin_progressbar.grid(row=0, column=1, padx=10, pady=5)
        
        self.lin_val_lbl = tk.Label(
            self.dash_frame, text="0.00 m/s", font=("Consolas", 10, "bold"),
            bg=self.bg_color, fg=self.fg_color
        )
        self.lin_val_lbl.grid(row=0, column=2, sticky="e", pady=5)

        # Angular Speed Gauge
        self.ang_label = tk.Label(
            self.dash_frame, text="Angular Speed:", font=("Consolas", 10),
            bg=self.bg_color, fg=self.fg_color
        )
        self.ang_label.grid(row=1, column=0, sticky="w", pady=5)
        
        self.ang_progressbar = ttk.Progressbar(self.dash_frame, length=180, mode="determinate")
        self.ang_progressbar.grid(row=1, column=1, padx=10, pady=5)
        
        self.ang_val_lbl = tk.Label(
            self.dash_frame, text="0.00 rad/s", font=("Consolas", 10, "bold"),
            bg=self.bg_color, fg=self.fg_color
        )
        self.ang_val_lbl.grid(row=1, column=2, sticky="e", pady=5)
        
        # Limits Frame
        self.limits_label = tk.Label(
            self.dash_frame, text="Max Limits: Linear: 0.15 m/s | Angular: 1.5 rad/s",
            font=("Consolas", 9), bg=self.bg_color, fg="#89b4fa"
        )
        self.limits_label.grid(row=2, column=0, columnspan=3, pady=10)

        # Steering Indicator UI
        self.steering_lbl = tk.Label(
            self.dash_frame, text="Steering Center", font=("Consolas", 10, "bold"),
            bg=self.bg_color, fg=self.fg_color
        )
        self.steering_lbl.grid(row=3, column=0, columnspan=3, pady=5)
        
        # Guide Label
        guide_text = (
            "--- Control Guide ---\n"
            "Accelerate/Turn: WASD / Arrow Keys\n"
            "Emergency Brake: SPACEBAR\n"
            "Linear Limits (+/-): Q / Z\n"
            "Angular Limits (+/-): E / C\n"
            "Keep Focus on this window to control the robot!"
        )
        self.guide_lbl = tk.Label(
            self.root, text=guide_text, font=("Consolas", 8),
            bg=self.panel_bg, fg="#a6adc8", justify="center", pady=8
        )
        self.guide_lbl.pack(fill="x", side="bottom")

    def setup_bindings(self):
        # Bind key presses
        self.root.bind("<KeyPress>", self.key_press_handler)
        self.root.bind("<KeyRelease>", self.key_release_handler)
        self.root.bind("<FocusIn>", lambda e: self.guide_lbl.configure(fg="#a6adc8"))
        self.root.bind("<FocusOut>", lambda e: self.guide_lbl.configure(fg=self.red_color))

    def key_press_handler(self, event):
        key = event.keysym.lower()
        
        # Reset Emergency Stop on any control key press (except space)
        if self.node.emergency_stop and key != "space":
            self.node.emergency_stop = False
            self.status_val.configure(text="RUNNING", fg=self.green_color)

        if key in ["w", "up"]:
            self.node.pressed_directions.add('forward')
        elif key in ["s", "down"]:
            self.node.pressed_directions.add('backward')
        elif key in ["a", "left"]:
            self.node.pressed_directions.add('left')
        elif key in ["d", "right"]:
            self.node.pressed_directions.add('right')
        elif key == "space":
            self.node.emergency_stop = True
            self.node.pressed_directions.clear()
            self.status_val.configure(text="EMERGENCY STOP (Active)", fg=self.red_color)
        elif key == "q":
            self.node.max_linear_vel = min(BURGER_MAX_LIN_VEL, self.node.max_linear_vel + LIN_VEL_STEP)
        elif key == "z":
            self.node.max_linear_vel = max(0.01, self.node.max_linear_vel - LIN_VEL_STEP)
        elif key == "e":
            self.node.max_angular_vel = min(BURGER_MAX_ANG_VEL, self.node.max_angular_vel + ANG_VEL_STEP)
        elif key == "c":
            self.node.max_angular_vel = max(0.1, self.node.max_angular_vel - ANG_VEL_STEP)

        self.node.update_velocity_targets()

    def key_release_handler(self, event):
        key = event.keysym.lower()
        
        if key in ["w", "up"]:
            self.node.pressed_directions.discard('forward')
        elif key in ["s", "down"]:
            self.node.pressed_directions.discard('backward')
        elif key in ["a", "left"]:
            self.node.pressed_directions.discard('left')
        elif key in ["d", "right"]:
            self.node.pressed_directions.discard('right')
            
        self.node.update_velocity_targets()

    def update_gui_elements(self):
        # Update linear speed
        linear_percent = abs(self.node.target_linear_vel) / BURGER_MAX_LIN_VEL * 100
        self.lin_progressbar['value'] = linear_percent
        self.lin_val_lbl.configure(text=f"{self.node.target_linear_vel:.2f} m/s")
        
        # Update angular speed
        angular_percent = abs(self.node.target_angular_vel) / BURGER_MAX_ANG_VEL * 100
        self.ang_progressbar['value'] = angular_percent
        self.ang_val_lbl.configure(text=f"{self.node.target_angular_vel:.2f} rad/s")
        
        # Update Limit details
        self.limits_label.configure(
            text=f"Max Limits: Linear: {self.node.max_linear_vel:.2f} m/s | Angular: {self.node.max_angular_vel:.2f} rad/s"
        )
        
        # Update steering wheel visual
        if self.node.target_angular_vel > 0:
            self.steering_lbl.configure(text="◀◀◀ [ STEER LEFT ]     ", fg=self.accent_color)
        elif self.node.target_angular_vel < 0:
            self.steering_lbl.configure(text="     [ STEER RIGHT ] ▶▶▶", fg=self.accent_color)
        else:
            self.steering_lbl.configure(text="[     STEER CENTER     ]", fg=self.fg_color)
            
        # Recursive loop call
        self.root.after(50, self.update_gui_elements)

def ros_spin_thread(node):
    rclpy.spin(node)

def main():
    # Initialize ROS 2
    rclpy.init(args=None)
    node = TeleopCarNode()
    
    # Spin ROS 2 in a background thread
    thread = threading.Thread(target=ros_spin_thread, args=(node,), daemon=True)
    thread.start()
    
    # Initialize Tkinter GUI
    root = tk.Tk()
    
    # Apply modern theme styling
    style = ttk.Style()
    style.theme_use("default")
    style.configure(
        "TProgressbar",
        thickness=15,
        troughcolor="#313244",
        background="#cba6f7",
        borderwidth=0
    )
    
    gui = TeleopGUI(root, node)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
