from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(
                package="rtmp_image_bridge",
                executable="rtmp_receiver",
                name="rtmp_receiver",
                output="screen",
                parameters=[
                    {
                        "rtmp_base_url": "rtmp://0.0.0.0:1935/live",
                        "stream_key": "",
                        "frame_id": "dji_mini4_pro_optical_frame",
                        "fps": 30,
                    }
                ],
            )
        ]
    )
