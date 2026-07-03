from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    transfer_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("transfer"),
                "launch",
                "transfer_launch.py"
            )
        )
    )

    heartbeat = Node(
        package="lite3_nav",
        executable="heartbeat",
        name="heartbeat",
        output="screen"
    )

    return LaunchDescription([
        transfer_launch,
        heartbeat,
    ])
