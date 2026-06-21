# Mode B Design: Head-Mounted ZED Mini + Isaac ROS Visual SLAM

The AI Worker SG2 head can move, so Isaac ROS Visual SLAM must not use `base_link` as its `base_frame`.

## Rule

Visual SLAM estimates camera-rig odometry only:

```text
base_frame = zed_camera_center
odom_frame = odom_vslam
```

Visual SLAM TF publishing is disabled:

```text
publish_map_to_odom_tf = false
publish_odom_to_base_tf = false
```

A separate converter node computes base_link odometry:

```text
T_odom_base = T_odom_camera * inverse(T_base_camera)
```

Input:

```text
/visual_slam/tracking/odometry
/tf
/tf_static
```

Output:

```text
/odometry/visual_slam_base
```

Initial input topics:

```text
/zed/zed_node/left_gray/image_rect_gray
/zed/zed_node/right_gray/image_rect_gray
/zed/zed_node/left_gray/camera_info
/zed/zed_node/right_gray/camera_info
```

Initial frames:

```yaml
base_frame: zed_camera_center
camera_optical_frames:
  - zed_left_camera_optical_frame
  - zed_right_camera_optical_frame
robot_base_frame: base_link
```
