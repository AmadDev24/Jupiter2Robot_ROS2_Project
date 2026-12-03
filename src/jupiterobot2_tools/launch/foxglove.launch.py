"""Foxglove bridge for Jupiter2.

Open Foxglove (desktop app or https://app.foxglove.dev), choose
"Open connection" -> "Foxglove WebSocket" -> ws://<robot-ip>:8765

  ros2 launch jupiterobot2_tools foxglove.launch.py
  ros2 launch jupiterobot2_tools foxglove.launch.py use_sim_time:=true      # Gazebo
  ros2 launch jupiterobot2_tools foxglove.launch.py images:=false           # save Wi-Fi
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

ALL_TOPICS = ['.*']
# Every topic except raw/compressed images and point clouds
NO_IMAGES = ['^(?!.*(image_raw|depth|points|compressed|_result)).*$']


def bridge(context):
    images = LaunchConfiguration('images').perform(context).lower() in ('true', '1', 'yes')
    return [Node(
        package='foxglove_bridge',
        executable='foxglove_bridge',
        name='foxglove_bridge',
        output='screen',
        parameters=[{
            'port': int(LaunchConfiguration('port').perform(context)),
            'address': LaunchConfiguration('address').perform(context),
            'use_sim_time': LaunchConfiguration('use_sim_time').perform(context).lower()
            in ('true', '1', 'yes'),
            'topic_whitelist': ALL_TOPICS if images else NO_IMAGES,
            # Allow Foxglove to load meshes from package:// URIs for the 3D panel
            'asset_uri_allowlist': [r'^package://(?:\w+/)*\w+\.(?:dae|fbx|glb|gltf|jpeg|jpg|mtl|obj|png|stl|tif|tiff|urdf|webp|xacro)$'],
            'send_buffer_limit': 10000000,
        }],
    )]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='8765'),
        DeclareLaunchArgument('address', default_value='0.0.0.0',
                              description='Interface to listen on (0.0.0.0 = all)'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        DeclareLaunchArgument('images', default_value='true',
                              description='Bridge camera images and point clouds'),
        OpaqueFunction(function=bridge),
    ])
