import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('ai_worker_zed_vslam')
    params_file = os.path.join(pkg_share, 'config', 'camera_odom_to_base_odom.yaml')

    converter = Node(
        package='ai_worker_zed_vslam',
        executable='camera_odom_to_base_odom',
        name='camera_odom_to_base_odom',
        output='screen',
        parameters=[params_file],
    )

    return LaunchDescription([converter])
