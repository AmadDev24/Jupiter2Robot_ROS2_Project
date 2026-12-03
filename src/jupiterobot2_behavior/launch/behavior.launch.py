"""Run a Jupiter2 behaviour tree.

  ros2 launch jupiterobot2_behavior behavior.launch.py                      # voice_delivery
  ros2 launch jupiterobot2_behavior behavior.launch.py tree:=patrol
  ros2 launch jupiterobot2_behavior behavior.launch.py use_sim_time:=true   # with Gazebo
  ros2 launch jupiterobot2_behavior behavior.launch.py locations_file:=/path/to/locations.yaml

Needs Nav2 running (nav2_bringup with a map). The voice tree also needs
jupiterobot2_voice stt_node.py and tts_node.py.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('jupiterobot2_behavior')
    return LaunchDescription([
        DeclareLaunchArgument('tree', default_value='voice_delivery',
                              description='voice_delivery | patrol'),
        DeclareLaunchArgument('locations_file',
                              default_value=PathJoinSubstitution([pkg, 'config', 'locations.yaml'])),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        Node(
            package='jupiterobot2_behavior',
            executable='behavior_tree',
            name='jupiter_behavior',
            output='screen',
            emulate_tty=True,
            parameters=[
                PathJoinSubstitution([pkg, 'config', 'behavior.yaml']),
                {
                    'tree': LaunchConfiguration('tree'),
                    'locations_file': LaunchConfiguration('locations_file'),
                    'use_sim_time': ParameterValue(LaunchConfiguration('use_sim_time'), value_type=bool),
                },
            ],
        ),
    ])
