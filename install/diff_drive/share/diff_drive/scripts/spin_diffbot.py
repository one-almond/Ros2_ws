#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class DiffBotSpin(Node):
    def __init__(self):
        super().__init__('diffbot_spin')
        self.publisher_ = self.create_publisher(Twist, '/diff_drive_controller/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.publish_cmd)  # 10 Hz
        self.get_logger().info("DiffBot spin node started. Publishing to /diff_drive_controller/cmd_vel")

    def publish_cmd(self):
        msg = Twist()
        msg.linear.x = 0.3   # forward speed [m/s]
        msg.angular.z = 0.0  # rotation [rad/s]
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = DiffBotSpin()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
