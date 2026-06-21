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
            ['resource/' + package_name] if os.path.exists('resource/' + package_name) else []),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'scripts'), glob('scripts/*.sh')),
        (os.path.join('share', package_name, 'docs'), glob('docs/*.md')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='you@example.com',
    description='Mode B integration for Isaac ROS Visual SLAM with a head-mounted ZED Mini.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'camera_odom_to_base_odom = ai_worker_zed_vslam.camera_odom_to_base_odom:main',
        ],
    },
)
