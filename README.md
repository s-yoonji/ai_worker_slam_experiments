# ai_worker_zed_vslam

Mode B integration for Isaac ROS Visual SLAM with a head-mounted ZED Mini on AI Worker SG2.

## Mode B summary

The head can move, so Isaac ROS Visual SLAM estimates the camera rig pose, not the robot base pose.

```text
Isaac ROS Visual SLAM:
  base_frame = zed_camera_center
  output = /visual_slam/tracking/odometry

Converter:
  input  = /visual_slam/tracking/odometry
  TF     = base_link -> zed_camera_center
  output = /odometry/visual_slam_base
```

## Design document

See:

```text
docs/mode_b_design.md
```
