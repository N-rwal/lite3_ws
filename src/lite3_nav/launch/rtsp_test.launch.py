import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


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

def generate_launch_description():

    rtsp_url = (
        "rtsp://192.168.0.216:5554/test"
    )


    pipeline = (
        "rtspsrc location=rtsp://192.168.1.120:8554/test latency=50 ! "
        "rtph264depay ! "
        "avdec_h264 ! "
        "videoconvert"
    )

    return LaunchDescription([

        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='camera_tf',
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
        ),
        Node(
            package='gscam',
            executable='gscam_node',
            name='camera',
            output='screen',
            parameters=[
                {
                    'gscam_config': pipeline,
                    'frame_id': 'camera_link',
                    'camera_info_url': f'file://{camera_info}',
                    'use_gst_timestamps': True
                }
            ]
        ),
        Node(
            package='image_proc',
            executable='rectify_node',
            namespace='camera/color',
            output='screen',
            remappings=[
                ('image', '/camera/image_raw'),
                ('camera_info', '/camera/camera_info'),
            ]
        ),
        Node(
            package='topic_tools',
            executable='relay',
            name='camera_info_relay',
            arguments=[
                '/camera/camera_info',
                '/camera/color/camera_info'
            ]
        ),
        Node(
            package='apriltag_ros',
            executable='apriltag_node',
            name='apriltag',
            output='screen',
            remappings=[
                ('image_rect', '/camera/color/image_rect'),
                ('camera_info', '/camera/camera_info'),
            ],
            parameters=[apriltag_config]
        ),
    ])
