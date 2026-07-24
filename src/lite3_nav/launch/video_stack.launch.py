import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


lite3_nav_dir = get_package_share_directory("lite3_nav")
camera_info = os.path.join(
    get_package_share_directory('lite3_nav'),
    'config',
    'camera.yaml'
)
apriltag_config = os.path.join(
    get_package_share_directory('lite3_nav'),
    'config',
    'aprilconf.yaml'
)
camera_config = os.path.join(
    lite3_nav_dir,
    "config",
    "camera.yaml"
)

def generate_launch_description():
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
                '-1.5708',     # roll +90° - 1.5708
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
                    "rtspsrc location=rtsp://10.10.0.1:5554/test latency=50 ! "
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


    return LaunchDescription([
        camera_static_tf,
        gscam_node,
        rectify_node,
        camera_info_relay,
        apriltag_node
    ])
