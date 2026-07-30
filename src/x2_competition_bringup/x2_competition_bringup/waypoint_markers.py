#!/usr/bin/env python3

import math
from pathlib import Path

import rclpy
import yaml
from ament_index_python.packages import get_package_share_directory
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from visualization_msgs.msg import Marker, MarkerArray


PACKAGE_NAME = "x2_competition_bringup"


class WaypointMarkerNode(Node):
    def __init__(self):
        super().__init__("competition_waypoint_markers")

        default_config = (
            Path(get_package_share_directory(PACKAGE_NAME))
            / "config"
            / "competition_waypoints.yaml"
        )
        self.declare_parameter("config_file", str(default_config))
        self.declare_parameter("profile", "mujoco")

        config_file = Path(
            self.get_parameter("config_file").get_parameter_value().string_value
        )
        profile_name = (
            self.get_parameter("profile").get_parameter_value().string_value
        )

        with config_file.open("r", encoding="utf-8") as stream:
            config = yaml.safe_load(stream)

        profiles = config.get("profiles", {})
        if profile_name not in profiles:
            available = ", ".join(sorted(profiles))
            raise ValueError(
                f"Unknown profile '{profile_name}'. Available: {available}"
            )

        self.profile_name = profile_name
        self.profile = profiles[profile_name]

        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.publisher = self.create_publisher(
            MarkerArray, "/competition/waypoints", qos
        )
        self.timer = self.create_timer(1.0, self.publish_markers)

        self.get_logger().info(
            f"Loaded waypoint profile '{profile_name}' from {config_file}"
        )

    @staticmethod
    def valid_pose(waypoint):
        return isinstance(waypoint.get("x"), (int, float)) and isinstance(
            waypoint.get("y"), (int, float)
        )

    def publish_markers(self):
        frame_id = self.profile.get("frame_id", "map")
        markers = MarkerArray()
        marker_id = 0

        for name, waypoint in self.profile.get("waypoints", {}).items():
            if not self.valid_pose(waypoint):
                continue

            yaw = float(waypoint.get("yaw", 0.0))
            x = float(waypoint["x"])
            y = float(waypoint["y"])
            z = float(waypoint.get("z", 0.05))

            sphere = Marker()
            sphere.header.frame_id = frame_id
            sphere.header.stamp = self.get_clock().now().to_msg()
            sphere.ns = "competition_waypoints"
            sphere.id = marker_id
            marker_id += 1
            sphere.type = Marker.SPHERE
            sphere.action = Marker.ADD
            sphere.pose.position.x = x
            sphere.pose.position.y = y
            sphere.pose.position.z = z
            sphere.pose.orientation.z = math.sin(yaw / 2.0)
            sphere.pose.orientation.w = math.cos(yaw / 2.0)
            sphere.scale.x = 0.22
            sphere.scale.y = 0.22
            sphere.scale.z = 0.08
            sphere.color.r = 0.10
            sphere.color.g = 0.75
            sphere.color.b = 0.95
            sphere.color.a = 0.90
            markers.markers.append(sphere)

            label = Marker()
            label.header = sphere.header
            label.ns = "competition_waypoint_labels"
            label.id = marker_id
            marker_id += 1
            label.type = Marker.TEXT_VIEW_FACING
            label.action = Marker.ADD
            label.pose.position.x = x
            label.pose.position.y = y
            label.pose.position.z = z + 0.28
            label.pose.orientation.w = 1.0
            label.scale.z = 0.16
            label.color.r = 1.0
            label.color.g = 1.0
            label.color.b = 1.0
            label.color.a = 1.0
            label.text = name
            markers.markers.append(label)

        self.publisher.publish(markers)

        if not markers.markers:
            self.get_logger().warning(
                f"Profile '{self.profile_name}' has no calibrated waypoints. "
                "Fill config/competition_waypoints.yaml before using it."
            )
        self.timer.cancel()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = WaypointMarkerNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()

