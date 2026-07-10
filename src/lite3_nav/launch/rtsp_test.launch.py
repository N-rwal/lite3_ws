from launch import LaunchDescription
from launch_ros.actions import Node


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
            name='cam_1_tf',
            arguments=[
                '0.25',
                '0.0',
                '0.0',
                '0.0',
                '0.0',
                '0.0',
                'base_link',
                'cam_1_link'
            ]
        ),

        Node(
            package='gscam',
            executable='gscam_node',
            name='cam_1',
            output='screen',
            parameters=[
                {
                    'gscam_config': pipeline,
                    'frame_id': 'cam_1_link',
                    'use_gst_timestamps': True
                }
            ],
            remappings=[
                ('image_raw', '/cam_1/color/image_raw')
            ]
        )
    ])
