#!/usr/bin/env python3

"""A simulation-only, bounded version of the official localmotion.py."""

import argparse
import time

import rclpy
from rclpy.node import Node

from aimdk_msgs.msg import McLocomotionVelocity
from aimdk_msgs.srv import SetMcInputSource


TOPIC = "/aima/mc/locomotion/velocity"
INPUT_SERVICE = "/aimdk_5Fmsgs/srv/SetMcInputSource"
SOURCE_NAME = "raicom_safe_sim"


class SafeForward(Node):
    def __init__(self) -> None:
        super().__init__("raicom_safe_forward")
        self.publisher = self.create_publisher(
            McLocomotionVelocity, TOPIC, 10
        )
        self.input_client = self.create_client(
            SetMcInputSource, INPUT_SERVICE
        )

    def register_input_source(self) -> bool:
        if not self.input_client.wait_for_service(timeout_sec=5.0):
            self.get_logger().error(
                f"控制源服务不可用：{INPUT_SERVICE}"
            )
            return False

        request = SetMcInputSource.Request()
        request.action.value = 1001
        request.input_source.name = SOURCE_NAME
        request.input_source.priority = 40
        request.input_source.timeout = 1000

        future = self.input_client.call_async(request)
        rclpy.spin_until_future_complete(
            self, future, timeout_sec=2.0
        )
        if not future.done() or future.result() is None:
            self.get_logger().error("注册控制源超时或失败")
            return False

        self.get_logger().info("控制源注册完成")
        return True

    def publish_velocity(self, forward: float) -> None:
        message = McLocomotionVelocity()
        message.header.stamp = self.get_clock().now().to_msg()
        message.source = SOURCE_NAME
        message.forward_velocity = forward
        message.lateral_velocity = 0.0
        message.angular_velocity = 0.0
        self.publisher.publish(message)

    def move(self, speed: float, duration: float) -> None:
        deadline = time.monotonic() + duration
        self.get_logger().info(
            f"仿真低速前进：{speed:.2f} m/s，{duration:.1f} s"
        )
        while time.monotonic() < deadline:
            self.publish_velocity(speed)
            time.sleep(0.02)

    def stop(self) -> None:
        self.get_logger().info("连续发送零速度停止")
        for _ in range(50):
            self.publish_velocity(0.0)
            time.sleep(0.02)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="仅用于 MuJoCo 的低速短距离控制验证"
    )
    parser.add_argument(
        "--simulation",
        action="store_true",
        help="确认当前连接的是 MuJoCo 仿真而不是真机",
    )
    parser.add_argument("--speed", type=float, default=0.10)
    parser.add_argument("--duration", type=float, default=1.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.simulation:
        raise SystemExit(
            "安全阻止执行：必须添加 --simulation 明确确认当前为仿真。"
        )
    if not 0.0 < args.speed <= 0.20:
        raise SystemExit("首次测试速度必须在 0～0.20 m/s 之间。")
    if not 0.0 < args.duration <= 3.0:
        raise SystemExit("首次测试时间必须在 0～3 秒之间。")

    rclpy.init()
    node = SafeForward()
    try:
        if not node.register_input_source():
            raise SystemExit(1)
        node.move(args.speed, args.duration)
    except KeyboardInterrupt:
        node.get_logger().warning("收到 Ctrl+C，立即停止")
    finally:
        node.stop()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
