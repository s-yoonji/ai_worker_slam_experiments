#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry


class VslamOdomToPose(Node):
    def __init__(self):
        super().__init__('vslam_odom_to_pose')

        self.declare_parameter('input_odom_topic', '/visual_slam/tracking/odometry')
        self.declare_parameter('output_pose_topic', '/vslam/pose_for_nvblox')
        self.declare_parameter('output_frame_id', 'odom_vslam')

        self.input_odom_topic = self.get_parameter('input_odom_topic').value
        self.output_pose_topic = self.get_parameter('output_pose_topic').value
        self.output_frame_id = self.get_parameter('output_frame_id').value

        self.pub = self.create_publisher(PoseStamped, self.output_pose_topic, 10)
        self.sub = self.create_subscription(
            Odometry,
            self.input_odom_topic,
            self.odom_callback,
            10,
        )

        self.get_logger().info(
            f'Converting {self.input_odom_topic} to {self.output_pose_topic}, '
            f'output_frame_id={self.output_frame_id}'
        )

    def odom_callback(self, msg: Odometry):
        pose = PoseStamped()
        pose.header = msg.header

        if self.output_frame_id:
            pose.header.frame_id = self.output_frame_id

        pose.pose = msg.pose.pose
        self.pub.publish(pose)


def main():
    rclpy.init()
    node = VslamOdomToPose()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
