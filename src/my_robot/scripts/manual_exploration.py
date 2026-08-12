#!/usr/bin/env python3
"""
Phase 1: manual exploration.

Reads odometry while the robot is teleoperated and saves selected positions
as patrol waypoints.
"""

import json
import os
from pathlib import Path
import select
import sys
import termios
import tty

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


def default_waypoints_file() -> Path:
    configured = os.environ.get("WAYPOINTS_FILE")
    if configured:
        return Path(configured)

    repo_root = Path(__file__).resolve().parents[3]
    return repo_root / "data" / "waypoints.json"


class ManualExploration(Node):
    def __init__(self):
        super().__init__("manual_exploration")

        self.create_subscription(Odometry, "/odom", self.odom_callback, 10)
        self.current_pose = None
        self.waypoints = {}
        self.waypoint_count = 0
        self.waypoints_file = default_waypoints_file()
        self.settings = termios.tcgetattr(sys.stdin)

        self.get_logger().info("=" * 50)
        self.get_logger().info("Manual exploration mode")
        self.get_logger().info("=" * 50)
        self.get_logger().info("Commands:")
        self.get_logger().info("  s: save current position")
        self.get_logger().info("  l: list saved waypoints")
        self.get_logger().info("  d: write waypoints to JSON")
        self.get_logger().info("  q: quit")

    def odom_callback(self, msg):
        self.current_pose = msg.pose.pose

    def save_waypoint(self):
        if self.current_pose is None:
            self.get_logger().warn("No odometry received yet")
            return

        self.waypoint_count += 1
        name = f"waypoint{self.waypoint_count}"
        self.waypoints[name] = {
            "x": self.current_pose.position.x,
            "y": self.current_pose.position.y,
            "z": self.current_pose.position.z,
        }

        self.get_logger().info(
            f"Saved {name}: ({self.current_pose.position.x:.2f}, "
            f"{self.current_pose.position.y:.2f})"
        )

    def list_waypoints(self):
        self.get_logger().info(f"Saved waypoints: {len(self.waypoints)}")
        for name, position in self.waypoints.items():
            self.get_logger().info(f"  {name}: ({position['x']:.2f}, {position['y']:.2f})")

    def save_to_file(self):
        self.waypoints_file.parent.mkdir(parents=True, exist_ok=True)
        with self.waypoints_file.open("w", encoding="utf-8") as file:
            json.dump(self.waypoints, file, indent=2)

        self.get_logger().info(f"Saved waypoint file: {self.waypoints_file}")

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        select.select([sys.stdin], [], [], 0)
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key


def main():
    rclpy.init()
    node = ManualExploration()

    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)

            if select.select([sys.stdin], [], [], 0)[0]:
                key = node.get_key()

                if key == "s":
                    node.save_waypoint()
                elif key == "l":
                    node.list_waypoints()
                elif key == "d":
                    node.save_to_file()
                    node.list_waypoints()
                elif key == "q":
                    node.get_logger().info("Quit")
                    break
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, node.settings)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
