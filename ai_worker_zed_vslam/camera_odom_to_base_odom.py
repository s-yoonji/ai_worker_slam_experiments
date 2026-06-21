#!/usr/bin/env python3

import math
from typing import List

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.time import Time

from geometry_msgs.msg import Pose, TransformStamped
from nav_msgs.msg import Odometry
from tf2_ros import Buffer, TransformBroadcaster, TransformException, TransformListener


Matrix4 = List[List[float]]


def identity_matrix() -> Matrix4:
    return [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def matmul(a: Matrix4, b: Matrix4) -> Matrix4:
    out = [[0.0 for _ in range(4)] for _ in range(4)]
    for i in range(4):
        for j in range(4):
            out[i][j] = sum(a[i][k] * b[k][j] for k in range(4))
    return out


def quat_to_rot(qx: float, qy: float, qz: float, qw: float) -> List[List[float]]:
    n = qx * qx + qy * qy + qz * qz + qw * qw
    if n < 1e-12:
        return [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]

    s = 2.0 / n
    x = qx
    y = qy
    z = qz
    w = qw

    xx = x * x * s
    yy = y * y * s
    zz = z * z * s
    xy = x * y * s
    xz = x * z * s
    yz = y * z * s
    wx = w * x * s
    wy = w * y * s
    wz = w * z * s

    return [
        [1.0 - yy - zz, xy - wz, xz + wy],
        [xy + wz, 1.0 - xx - zz, yz - wx],
        [xz - wy, yz + wx, 1.0 - xx - yy],
    ]


def rot_to_quat(r: List[List[float]]):
    trace = r[0][0] + r[1][1] + r[2][2]

    if trace > 0.0:
        s = math.sqrt(trace + 1.0) * 2.0
        qw = 0.25 * s
        qx = (r[2][1] - r[1][2]) / s
        qy = (r[0][2] - r[2][0]) / s
        qz = (r[1][0] - r[0][1]) / s
    elif r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        s = math.sqrt(1.0 + r[0][0] - r[1][1] - r[2][2]) * 2.0
        qw = (r[2][1] - r[1][2]) / s
        qx = 0.25 * s
        qy = (r[0][1] + r[1][0]) / s
        qz = (r[0][2] + r[2][0]) / s
    elif r[1][1] > r[2][2]:
        s = math.sqrt(1.0 + r[1][1] - r[0][0] - r[2][2]) * 2.0
        qw = (r[0][2] - r[2][0]) / s
        qx = (r[0][1] + r[1][0]) / s
        qy = 0.25 * s
        qz = (r[1][2] + r[2][1]) / s
    else:
        s = math.sqrt(1.0 + r[2][2] - r[0][0] - r[1][1]) * 2.0
        qw = (r[1][0] - r[0][1]) / s
        qx = (r[0][2] + r[2][0]) / s
        qy = (r[1][2] + r[2][1]) / s
        qz = 0.25 * s

    norm = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
    if norm < 1e-12:
        return 0.0, 0.0, 0.0, 1.0

    return qx / norm, qy / norm, qz / norm, qw / norm


def pose_to_matrix(pose: Pose) -> Matrix4:
    r = quat_to_rot(
        pose.orientation.x,
        pose.orientation.y,
        pose.orientation.z,
        pose.orientation.w,
    )
    t = pose.position

    out = identity_matrix()
    for i in range(3):
        for j in range(3):
            out[i][j] = r[i][j]

    out[0][3] = t.x
    out[1][3] = t.y
    out[2][3] = t.z
    return out


def transform_to_matrix(transform) -> Matrix4:
    r = quat_to_rot(
        transform.rotation.x,
        transform.rotation.y,
        transform.rotation.z,
        transform.rotation.w,
    )
    t = transform.translation

    out = identity_matrix()
    for i in range(3):
        for j in range(3):
            out[i][j] = r[i][j]

    out[0][3] = t.x
    out[1][3] = t.y
    out[2][3] = t.z
    return out


def invert_rigid_transform(t: Matrix4) -> Matrix4:
    out = identity_matrix()

    # R inverse = R transpose
    for i in range(3):
        for j in range(3):
            out[i][j] = t[j][i]

    # t inverse = -R^T * p
    px = t[0][3]
    py = t[1][3]
    pz = t[2][3]

    out[0][3] = -(out[0][0] * px + out[0][1] * py + out[0][2] * pz)
    out[1][3] = -(out[1][0] * px + out[1][1] * py + out[1][2] * pz)
    out[2][3] = -(out[2][0] * px + out[2][1] * py + out[2][2] * pz)

    return out


def matrix_to_pose(t: Matrix4) -> Pose:
    pose = Pose()
    pose.position.x = t[0][3]
    pose.position.y = t[1][3]
    pose.position.z = t[2][3]

    r = [
        [t[0][0], t[0][1], t[0][2]],
        [t[1][0], t[1][1], t[1][2]],
        [t[2][0], t[2][1], t[2][2]],
    ]
    qx, qy, qz, qw = rot_to_quat(r)
    pose.orientation.x = qx
    pose.orientation.y = qy
    pose.orientation.z = qz
    pose.orientation.w = qw
    return pose


class CameraOdomToBaseOdom(Node):
    def __init__(self):
        super().__init__('camera_odom_to_base_odom')

        self.declare_parameter('input_odom_topic', '/visual_slam/tracking/odometry')
        self.declare_parameter('output_odom_topic', '/odometry/visual_slam_base')
        self.declare_parameter('robot_base_frame', 'base_link')
        self.declare_parameter('camera_frame', 'zed_camera_center')
        self.declare_parameter('output_odom_frame', 'odom_vslam')
        self.declare_parameter('tf_timeout_sec', 0.05)
        self.declare_parameter('publish_tf', False)
        self.declare_parameter('copy_twist', False)

        self.input_odom_topic = self.get_parameter('input_odom_topic').value
        self.output_odom_topic = self.get_parameter('output_odom_topic').value
        self.robot_base_frame = self.get_parameter('robot_base_frame').value
        self.camera_frame = self.get_parameter('camera_frame').value
        self.output_odom_frame = self.get_parameter('output_odom_frame').value
        self.tf_timeout_sec = float(self.get_parameter('tf_timeout_sec').value)
        self.publish_tf = bool(self.get_parameter('publish_tf').value)
        self.copy_twist = bool(self.get_parameter('copy_twist').value)

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.tf_broadcaster = TransformBroadcaster(self) if self.publish_tf else None

        self.pub = self.create_publisher(Odometry, self.output_odom_topic, 10)
        self.sub = self.create_subscription(
            Odometry,
            self.input_odom_topic,
            self.odom_callback,
            10,
        )

        self.last_warn_ns = 0

        self.get_logger().info(
            'camera_odom_to_base_odom started: '
            f'{self.input_odom_topic} -> {self.output_odom_topic}, '
            f'camera_frame={self.camera_frame}, base_frame={self.robot_base_frame}, '
            f'publish_tf={self.publish_tf}'
        )

    def warn_throttled(self, msg: str):
        now_ns = self.get_clock().now().nanoseconds
        if now_ns - self.last_warn_ns > 1_000_000_000:
            self.get_logger().warn(msg)
            self.last_warn_ns = now_ns

    def odom_callback(self, msg: Odometry):
        stamp = Time.from_msg(msg.header.stamp)

        try:
            # This returns the pose of camera_frame in robot_base_frame:
            # T_base_camera.
            base_to_camera_tf = self.tf_buffer.lookup_transform(
                self.robot_base_frame,
                self.camera_frame,
                stamp,
                timeout=Duration(seconds=self.tf_timeout_sec),
            )
        except TransformException as ex:
            self.warn_throttled(
                f'Cannot lookup TF {self.robot_base_frame} -> {self.camera_frame}: {ex}'
            )
            return

        t_odom_camera = pose_to_matrix(msg.pose.pose)
        t_base_camera = transform_to_matrix(base_to_camera_tf.transform)
        t_camera_base = invert_rigid_transform(t_base_camera)

        # T_odom_base = T_odom_camera * inverse(T_base_camera)
        t_odom_base = matmul(t_odom_camera, t_camera_base)

        out = Odometry()
        out.header.stamp = msg.header.stamp
        out.header.frame_id = self.output_odom_frame or msg.header.frame_id
        out.child_frame_id = self.robot_base_frame
        out.pose.pose = matrix_to_pose(t_odom_base)

        # First implementation: copy pose covariance.
        # Later, rotate/tune covariance explicitly for robot_localization.
        out.pose.covariance = msg.pose.covariance

        if self.copy_twist:
            out.twist = msg.twist
        else:
            # Do not trust camera twist as base twist while the head can move.
            out.twist.covariance[0] = 1e6
            out.twist.covariance[7] = 1e6
            out.twist.covariance[14] = 1e6
            out.twist.covariance[21] = 1e6
            out.twist.covariance[28] = 1e6
            out.twist.covariance[35] = 1e6

        self.pub.publish(out)

        if self.publish_tf and self.tf_broadcaster is not None:
            tf_msg = TransformStamped()
            tf_msg.header.stamp = out.header.stamp
            tf_msg.header.frame_id = out.header.frame_id
            tf_msg.child_frame_id = out.child_frame_id
            tf_msg.transform.translation.x = out.pose.pose.position.x
            tf_msg.transform.translation.y = out.pose.pose.position.y
            tf_msg.transform.translation.z = out.pose.pose.position.z
            tf_msg.transform.rotation = out.pose.pose.orientation
            self.tf_broadcaster.sendTransform(tf_msg)


def main():
    rclpy.init()
    node = CameraOdomToBaseOdom()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
