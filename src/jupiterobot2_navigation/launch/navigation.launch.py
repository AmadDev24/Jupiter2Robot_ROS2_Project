"""Nav2 for Jupiter Robot 2.

  ros2 launch jupiterobot2_navigation navigation.launch.py                     # sim
  ros2 launch jupiterobot2_navigation navigation.launch.py use_sim_time:=false \
      map:=/path/to/robotic_lab.yaml                                           # robot

params_file defaults to this package's config/nav2_params.yaml when it exists.
Create it once from the stock file and tune it for Jupiter (robot_radius /
footprint, max_vel_x, inflation_radius, costmap sources):
  cp /opt/ros/$ROS_DISTRO/share/nav2_bringup/params/nav2_params.yaml \
     src/jupiterobot2_navigation/config/nav2_params.yaml
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    this_dir = get_package_share_directory('jupiterobot2_navigation')
    gazebo_dir = get_package_share_directory('jupiterobot2_gazebo')

    own_params = os.path.join(this_dir, 'config', 'nav2_params.yaml')
    default_params = own_params if os.path.isfile(own_params) else os.path.join(
        nav2_bringup_dir, 'params', 'nav2_params.yaml')

    return LaunchDescription([
        DeclareLaunchArgument(
            'map', default_value=os.path.join(gazebo_dir, 'maps', 'robocup_map.yaml')),
        DeclareLaunchArgument('params_file', default_value=default_params),
        DeclareLaunchArgument('use_sim_time', default_value='true'),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')),
            launch_arguments={
                'map': LaunchConfiguration('map'),
                'use_sim_time': LaunchConfiguration('use_sim_time'),
                'params_file': LaunchConfiguration('params_file'),
                'autostart': 'true',
            }.items(),
        ),
    ])
