"""Spawns Jupiter2 in the RoboCup 2024 arena (kept for older commands/notes).

Thin wrapper around gazebo.launch.py (Gazebo Fortress). All of its arguments
(gui, x, y, z, yaw, verbosity) can be passed through, and world:= can still
override the default.
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='robocup_2024'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare('jupiterobot2_gazebo'), 'launch', 'gazebo.launch.py'])),
            launch_arguments={'world': LaunchConfiguration('world')}.items(),
        ),
    ])
