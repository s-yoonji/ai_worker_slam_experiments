#!/usr/bin/env bash
set -euo pipefail

echo "== ROS distro =="
echo "${ROS_DISTRO:-ROS_DISTRO_NOT_SET}"

echo
echo "== ZED gray image topics =="
ros2 topic info /zed/zed_node/left_gray/image_rect_gray || true
ros2 topic info /zed/zed_node/right_gray/image_rect_gray || true

echo
echo "== ZED camera info topics =="
ros2 topic echo /zed/zed_node/left_gray/camera_info --once || true
ros2 topic echo /zed/zed_node/right_gray/camera_info --once || true

echo
echo "== Image rate check: left =="
timeout 8s ros2 topic hz --window 100 /zed/zed_node/left_gray/image_rect_gray || true

echo
echo "== Image rate check: right =="
timeout 8s ros2 topic hz --window 100 /zed/zed_node/right_gray/image_rect_gray || true

echo
echo "== ZED stereo rig TF: center -> left optical =="
timeout 5s ros2 run tf2_ros tf2_echo zed_camera_center zed_left_camera_optical_frame || true

echo
echo "== ZED stereo rig TF: center -> right optical =="
timeout 5s ros2 run tf2_ros tf2_echo zed_camera_center zed_right_camera_optical_frame || true

echo
echo "== Base to camera TF. This should change when the head moves =="
timeout 5s ros2 run tf2_ros tf2_echo base_link zed_camera_center || true
