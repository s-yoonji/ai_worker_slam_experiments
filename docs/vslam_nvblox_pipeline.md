# ZED Mini + Isaac ROS Visual SLAM + Nvblox

## Goal

Use the robot-mounted ZED Mini to build a dense 3D reconstruction / mesh map.

## Runtime graph

```text
ZED stereo gray images
  -> Isaac ROS Visual SLAM
  -> /visual_slam/tracking/odometry
  -> vslam_odom_to_pose
  -> /vslam/pose_for_nvblox

ZED depth/color images
  + /vslam/pose_for_nvblox
  -> Isaac ROS Nvblox
  -> mesh / tsdf / color layer / map slice
```

## First debug policy

Do not run ZED wrapper on the public computer.
ZED Mini is connected to the robot.
Public computer subscribes to robot ROS topics over the USB network.
Start with static TSDF mapping.
Add robot_localization/Nav2 later.
