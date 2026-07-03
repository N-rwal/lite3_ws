#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from transfer_interfaces.msg import MotionSimpleCMD


class HeartbeatNode(Node):
    def __init__(self):
        super().__init__("heartbeat")

        self.pub = self.create_publisher(
            MotionSimpleCMD,
            "/simple_cmd",
            10
        )

        self.timer = self.create_timer(
            0.5,  # 2 Hz
            self.send_heartbeat
        )

        self.get_logger().info("Heartbeat started")

    def send_heartbeat(self):
        msg = MotionSimpleCMD()

        msg.cmd_code = 0x21040001
        msg.size = 0
        msg.type = 0

        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    node = HeartbeatNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
