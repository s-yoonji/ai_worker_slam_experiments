#!/usr/bin/env bash
set -euo pipefail

mkdir -p bags
BAG_NAME="bags/mode_b_debug_$(date +%Y%m%d_%H%M%S)"

ros2 bag record -o "${BAG_NAME}" \
  /zed/zed_node/left_gray/image_rect_gray \
  /zed/zed_node/right_gray/image_rect_gray \
  /zed/zed_node/left_gray/camera_info \
  /zed/zed_node/right_gray/camera_info \
  /tf \
  /tf_static \
  /visual_slam/status \
  /visual_slam/tracking/odometry \
  /odometry/visual_slam_base \
  /diagnostics
