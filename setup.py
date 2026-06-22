from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'ai_worker_zed_vslam'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'scripts'), glob('scripts/*.sh')),
        (os.path.join('share', package_name, 'docs'), glob('docs/*.md')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='syj',
    maintainer_email='syj@example.com',
    description='AI Worker SG2 ZED Mini Isaac ROS Visual SLAM and Nvblox integration.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'vslam_odom_to_pose = ai_worker_zed_vslam.vslam_odom_to_pose:main',
            'camera_odom_to_base_odom = ai_worker_zed_vslam.camera_odom_to_base_odom:main',
        ],
    },
)
