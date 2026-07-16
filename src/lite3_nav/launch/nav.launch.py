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
    
    heartbeat = Node(
        package="lite3_nav",
        executable="heartbeat",
        name="heartbeat",
        output="screen"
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

    laser_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="laser_tf",
        arguments=[
            "0.1",
            "0.0",
            "0.1",
            "0.0",
            "0.0",
            "0.0",
            "base_link",
            "laser"
        ]
    )

    scan_filter = Node(
        package="lite3_nav",
        executable="scan_angle_filter",
        name="scan_angle_filter",
        output="screen"
    )

    pub_map = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_odom',
        arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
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

    controller_node = Node(
        package='go2_robot_sdk',
        executable='nav_controller',
        name='nav_controller',
        output='screen'
    )

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("nav2_bringup"),
                "launch",
                "localization_launch.py"
            )
        ),
        launch_arguments={
            "map": os.path.join(
                lite3_nav_dir,
                "map",
                "office.yaml"
            ),
            "params_file": os.path.join(
                lite3_nav_dir,
                "config",
                "nav2_params_navigation.yaml"
            ),
            "use_sim_time": "false"
        }.items()
    )

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("nav2_bringup"),
                "launch",
                "navigation_launch.py"
            )
        ),
        launch_arguments={
            "params_file": os.path.join(
                lite3_nav_dir,
                "config",
                "nav2_params_navigation.yaml"
            ),
            "use_sim_time": "false"
        }.items()
    )

    return LaunchDescription([
        transfer_launch,    #the udp - ros bridge
        lidar_launch,   #launch the lidar
        laser_tf,   #attach laser to base_link
        #scan_filter,    #future 180 degree mask
        rf2o_node,  #laser odometry
        ekf_node,   #laser odom and imu fuse
        #pub_map,   #debug map tf
        TimerAction(period=5.0, actions=[heartbeat]),   #wait for transfer, then keep heartbeat
        TimerAction(period=6.0, actions=[nav_mode, get_up]),    #after heartbeat, set robot in nav, rise
        localization,
        navigation,
        controller_node #service call listener for sequential nav points
    ])
