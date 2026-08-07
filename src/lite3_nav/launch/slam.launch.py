import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    lite3_nav_dir = get_package_share_directory("lite3_nav")
    sllidar_dir = get_package_share_directory("sllidar_ros2")
    transfer_dir = get_package_share_directory("transfer")

    transfer_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                transfer_dir,
                "launch",
                "transfer_launch.py"
            )
        )
    )

    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                sllidar_dir,
                "launch",
                "sllidar_s3_launch.py"
            )
        )
    )

    heartbeat = Node(
        package="lite3_nav",
        executable="heartbeat",
        name="heartbeat",
        output="screen"
    )

    scan_filter = Node(
        package="lite3_nav",
        executable="scan_angle_filter",
        name="scan_angle_filter",
        output="screen"
    )

    laser_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="laser_tf",
        arguments=[
            "0.1",      # x
            "0.0",      # y
            "0.1",      # z
            "0.0",      #-1.5708
            "0.0",
            "0.0",
            "base_link",
            "laser"
        ]
    )

    rf2o_node = Node(
        package="rf2o_laser_odometry",
        executable="rf2o_laser_odometry_node",
        name="rf2o_laser_odometry",
        output="screen",
        parameters=[{
            "laser_scan_topic": "/scan",
            "odom_topic": "/odom_rf2o",

            "publish_tf": False,

            "base_frame_id": "base_link",
            "odom_frame_id": "odom",

            "init_pose_from_topic": "",
            "freq": 10.0,
            "init_pose_from_topic": ""
        }]
    )

    ekf_node = Node(
        package="robot_localization",
        executable="ekf_node",
        name="ekf_filter_node",
        output="screen",
        parameters=[
            os.path.join(
                lite3_nav_dir,
                "config",
                "ekf.yaml"
            )
        ]
    )

    nav_mode = ExecuteProcess(
        cmd=[
            "ros2", "topic", "pub", "--once",
            "/simple_cmd",
            "transfer_interfaces/msg/MotionSimpleCMD",
            "{cmd_code: 0x21010C03, size: 0, type: 0}"
        ],
        output="screen"
    )
    get_up = ExecuteProcess(
        cmd=[
            "ros2", "topic", "pub", "--once",
            "/simple_cmd",
            "transfer_interfaces/msg/MotionSimpleCMD",
            "{cmd_code: 0x21010202, size: 0, type: 0}"
        ],
        output="screen"
    )


    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("slam_toolbox"),
                "launch",
                "online_async_launch.py"
            )
        ),
        launch_arguments={
            "slam_params_file": os.path.join(
                lite3_nav_dir,
                "config",
                "mapper_params_online_async.yaml"
            ),
            "use_sim_time": "false",
        }.items()
    )

    return LaunchDescription([
        transfer_launch,
        lidar_launch,
        laser_tf,
        rf2o_node,
        ekf_node,
        TimerAction(period=5.0, actions=[heartbeat]),
        TimerAction(period=6.0, actions=[nav_mode, get_up]),
        #scan_filter,
        slam
    ])
