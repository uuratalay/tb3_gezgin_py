import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    # Kurulu paketin config klasorundeki noktalar.yaml
    noktalar = os.path.join(
        get_package_share_directory('tb3_gezgin_py'),
        'config', 'noktalar.yaml')

    return LaunchDescription([
        Node(
            package='tb3_gezgin_py',
            executable='gezgin',
            name='gezgin',          # yaml anahtari 'gezgin' ile ESLESMELI
            output='screen',
            parameters=[noktalar],
        ),
    ])
