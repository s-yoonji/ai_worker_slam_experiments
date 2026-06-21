# ZED Mini + Isaac ROS Visual SLAM + Nvblox

## Goal

Build a dense 3D reconstruction / mesh map from the robot-mounted ZED Mini.

## Decision

Nvblox does not require Isaac ROS Visual SLAM specifically.
Nvblox requires depth + camera_info + pose.

For this robot, Isaac ROS Visual SLAM is kept as the pose source because:

- ZED Mini is mounted on a moving head.
- We want an Isaac ROS pose source that can later be fused with wheel odometry and IMU.
- Visual SLAM has already been verified to publish `/visual_slam/tracking/odometry`.

## Runtime graph

```text
/zed/zed_node/left_gray/image_rect_gray
/zed/zed_node/right_gray/image_rect_gray
/zed/zed_node/left_gray/camera_info
/zed/zed_node/right_gray/camera_info
    -> Isaac ROS Visual SLAM
    -> /visual_slam/tracking/odometry
    -> vslam_odom_to_pose
    -> /vslam/pose_for_nvblox

/zed/zed_node/depth/depth_registered
/zed/zed_node/depth/camera_info
/zed/zed_node/rgb/image_rect_color
/zed/zed_node/rgb/camera_info
/vslam/pose_for_nvblox
    -> Isaac ROS Nvblox
    -> /nvblox_node/mesh
    -> /nvblox_node/mesh_marker
    -> /nvblox_node/tsdf_layer
    -> /nvblox_node/color_layer
    -> /nvblox_node/static_map_slice
```

## First debug policy

Do not start with Nav2.
Do not start with robot_localization.
Do not start with people/dynamic mapping.

Start with static TSDF reconstruction only.
