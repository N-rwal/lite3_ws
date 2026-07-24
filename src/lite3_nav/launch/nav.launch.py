import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node


def generate_launch_description():

    #
    # ------------------------------------------------------------------
    # Paths
    # ------------------------------------------------------------------
    #

    lite3_nav_dir = get_package_share_directory("lite3_nav")
    sllidar_dir = get_package_share_directory("sllidar_ros2")
    transfer_dir = get_package_share_directory("transfer")
    nav2_dir = get_package_share_directory("nav2_bringup")

    map_file = os.path.join(
        lite3_nav_dir,
        "map",
        "office.yaml"
    )

    nav2_params = os.path.join(
        lite3_nav_dir,
        "config",
        "nav2_params_navigation.yaml"
    )

    ekf_config = os.path.join(
        lite3_nav_dir,
        "config",
        "ekf.yaml"
    )

    camera_config = os.path.join(
        lite3_nav_dir,
        "config",
        "camera.yaml"
    )

    apriltag_config = os.path.join(
        lite3_nav_dir,
        "config",
        "aprilconf.yaml"
    )

    #
    # ------------------------------------------------------------------
    # Robot Interface
    # ------------------------------------------------------------------
    #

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

    nav_mode = ExecuteProcess(
        cmd=[
            "ros2",
            "topic",
            "pub",
            "--once",
            "/simple_cmd",
            "transfer_interfaces/msg/MotionSimpleCMD",
            "{cmd_code: 0x21010C03, size: 0, type: 0}"
        ],
        output="screen"
    )

    get_up = ExecuteProcess(
        cmd=[
            "ros2",
            "topic",
            "pub",
            "--once",
            "/simple_cmd",
            "transfer_interfaces/msg/MotionSimpleCMD",
            "{cmd_code: 0x21010202, size: 0, type: 0}"
        ],
        output="screen"
    )

    #
    # ------------------------------------------------------------------
    # LiDAR
    # ------------------------------------------------------------------
    #

    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                sllidar_dir,
                "launch",
                "sllidar_s3_launch.py"
            )
        )
    )

    laser_static_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="laser_static_tf",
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

    laser_odometry = Node(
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

    #
    # ------------------------------------------------------------------
    # Localization
    # ------------------------------------------------------------------
    #

    ekf_localization = Node(
        package="robot_localization",
        executable="ekf_node",
        name="ekf_filter_node",
        output="screen",
        parameters=[ekf_config]
    )

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                nav2_dir,
                "launch",
                "localization_launch.py"
            )
        ),
        launch_arguments={
            "map": map_file,
            "params_file": nav2_params,
            "use_sim_time": "false"
        }.items()
    )

    #
    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    #

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                nav2_dir,
                "launch",
                "navigation_launch.py"
            )
        ),
        launch_arguments={
            "params_file": nav2_params,
            "use_sim_time": "false"
        }.items()
    )

    #
    # ------------------------------------------------------------------
    # Vision / Docking
    # ------------------------------------------------------------------
    #



    camera_static_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="camera_static_tf",
        arguments=[
                '0.25',
                '0.0',
                '0.0',
                '1.5708',     # roll +90°
                '0.0',
                '-1.5708',    # yaw -90°
                'base_link',
                'camera_link'
            ]
    )

    gscam_node = Node(
        package="gscam",
        executable="gscam_node",
        name="camera",
        output="screen",
        parameters=[
            {
                "gscam_config":
                    "rtspsrc location=rtsp://192.168.1.120:8554/test latency=50 ! "
                    "rtph264depay ! "
                    "avdec_h264 ! "
                    "videoconvert",
                "frame_id": "camera_link",
                "camera_info_url": f"file://{camera_config}",
                "use_gst_timestamps": True
            }
        ]
    )

    rectify_node = Node(
        package="image_proc",
        executable="rectify_node",
        namespace="camera/color",
        output="screen",
        remappings=[
            ("image", "/camera/image_raw"),
            ("camera_info", "/camera/camera_info")
        ]
    )

    camera_info_relay = Node(
        package="topic_tools",
        executable="relay",
        name="camera_info_relay",
        arguments=[
            "/camera/camera_info",
            "/camera/color/camera_info"
        ]
    )

    apriltag_node = Node(
        package="apriltag_ros",
        executable="apriltag_node",
        name="apriltag",
        output="screen",
        remappings=[
            ("image_rect", "/camera/color/image_rect"),
            ("camera_info", "/camera/color/camera_info")
        ],
        parameters=[
            apriltag_config
        ]
    )

    #
    # ------------------------------------------------------------------
    # Startup Sequence
    # ------------------------------------------------------------------
    #

    startup_sequence = [

        TimerAction(
            period=7.0,
            actions=[heartbeat]
        ),

        TimerAction(
            period=8.0,
            actions=[
                nav_mode,
                get_up
            ]
        )
    ]

    #
    # ------------------------------------------------------------------
    # Launch
    # ------------------------------------------------------------------
    #

    return LaunchDescription([
        transfer_launch,
        lidar_launch,
        laser_static_tf,
        laser_odometry,
        ekf_localization,
        localization,
        navigation,
        *startup_sequence,

        # camera_static_tf,
        # gscam_node,
        # rectify_node,
        # camera_info_relay,
        # apriltag_node
    ])
