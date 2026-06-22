import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    pkg_share = get_package_share_directory('ai_worker_zed_vslam')
    nvblox_params = os.path.join(pkg_share, 'config', 'nvblox_from_vslam.yaml')

    vslam_odom_to_pose = Node(
        package='ai_worker_zed_vslam',
        executable='vslam_odom_to_pose',
        name='vslam_odom_to_pose',
        output='screen',
        parameters=[{
            'input_odom_topic': '/visual_slam/tracking/odometry',
            'output_pose_topic': '/vslam/pose_for_nvblox',
            'output_frame_id': 'odom_vslam',
        }],
    )

    nvblox_node = ComposableNode(
        name='nvblox_node',
        package='nvblox_ros',
        plugin='nvblox::NvbloxNode',
        parameters=[nvblox_params],
        remappings=[
            ('camera_0/depth/image', '/zed/zed_node/depth/depth_registered'),
            ('camera_0/depth/camera_info', '/zed/zed_node/depth/camera_info'),
            ('camera_0/color/image', '/zed/zed_node/rgb/image_rect_color'),
            ('camera_0/color/camera_info', '/zed/zed_node/rgb/camera_info'),
            ('pose', '/vslam/pose_for_nvblox'),
        ],
    )

    nvblox_container = ComposableNodeContainer(
        name='nvblox_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container_mt',
        composable_node_descriptions=[nvblox_node],
        output='screen',
    )

    return LaunchDescription([
        vslam_odom_to_pose,
        nvblox_container,
    ])
