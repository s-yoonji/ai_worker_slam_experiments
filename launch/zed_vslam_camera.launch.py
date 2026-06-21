import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    pkg_share = get_package_share_directory('ai_worker_zed_vslam')
    params_file = os.path.join(pkg_share, 'config', 'zed_vslam_camera.yaml')

    visual_slam_node = ComposableNode(
        name='visual_slam_node',
        package='isaac_ros_visual_slam',
        plugin='nvidia::isaac_ros::visual_slam::VisualSlamNode',
        parameters=[params_file],
        remappings=[
            ('visual_slam/image_0', '/zed/zed_node/left_gray/image_rect_gray'),
            ('visual_slam/camera_info_0', '/zed/zed_node/left_gray/camera_info'),
            ('visual_slam/image_1', '/zed/zed_node/right_gray/image_rect_gray'),
            ('visual_slam/camera_info_1', '/zed/zed_node/right_gray/camera_info'),
        ],
    )

    container = ComposableNodeContainer(
        name='zed_vslam_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[visual_slam_node],
        output='screen',
    )

    return LaunchDescription([container])
