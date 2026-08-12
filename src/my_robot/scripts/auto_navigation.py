#!/usr/bin/env python3
"""
Phase 2: automatic waypoint patrol.

Loads saved waypoints and sends them to Navigation2 one by one.
"""

import json
import os
from pathlib import Path
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator


def default_waypoints_file() -> Path:
    configured = os.environ.get("WAYPOINTS_FILE")
    if configured:
        return Path(configured)

    # Repository layout: src/my_robot/scripts/auto_navigation.py
    repo_root = Path(__file__).resolve().parents[3]
    return repo_root / "data" / "waypoints.json"


class AutoNavigation(Node):
    def __init__(self):
        super().__init__("auto_navigation")
        self.navigator = BasicNavigator()
        self.waypoints_file = default_waypoints_file()
        self.waypoints = self.load_waypoints()

        self.get_logger().info("=" * 50)
        self.get_logger().info("Automatic waypoint patrol")
        self.get_logger().info("=" * 50)
        self.get_logger().info(f"Loaded waypoints: {len(self.waypoints)}")

    def load_waypoints(self):
        try:
            with self.waypoints_file.open("r", encoding="utf-8") as file:
                return json.load(file)
        except Exception as exc:
            self.get_logger().error(f"Failed to load waypoint file: {exc}")
            return {}

    def create_goal(self, x, y):
        goal = PoseStamped()
        goal.header.frame_id = "map"
        goal.header.stamp = self.navigator.get_clock().now().to_msg()
        goal.pose.position.x = x
        goal.pose.position.y = y
        goal.pose.position.z = 0.0
        goal.pose.orientation.w = 1.0
        return goal

    def go_to_waypoint(self, name):
        if name not in self.waypoints:
            self.get_logger().error(f"Waypoint not found: {name}")
            return False

        waypoint = self.waypoints[name]
        self.get_logger().info("-" * 50)
        self.get_logger().info(f"Moving to {name}")
        self.get_logger().info(f"Goal: ({waypoint['x']:.2f}, {waypoint['y']:.2f})")

        goal = self.create_goal(waypoint["x"], waypoint["y"])
        self.navigator.goToPose(goal)

        while not self.navigator.isTaskComplete():
            time.sleep(0.1)

        self.get_logger().info(f"Arrived at {name}")
        return True

    def patrol_all(self):
        self.get_logger().info("Starting patrol")
        time.sleep(3)

        for index in range(1, len(self.waypoints) + 1):
            name = f"waypoint{index}"
            if not self.go_to_waypoint(name):
                self.get_logger().warn("Patrol stopped")
                break
            time.sleep(2)

        self.get_logger().info("=" * 50)
        self.get_logger().info("Patrol complete")
        self.get_logger().info("=" * 50)


def main():
    rclpy.init()
    node = AutoNavigation()

    try:
        node.patrol_all()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
