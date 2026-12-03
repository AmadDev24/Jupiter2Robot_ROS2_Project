"""Jupiter2 in Gazebo Fortress (Ignition Gazebo 6) with ROS 2 Humble.

Starts:
  * Gazebo Fortress with the chosen world (ros_gz_sim)
  * robot_state_publisher with jupiter2_pro.urdf.xacro (use_sim_time)
  * spawns the robot (ros_gz_sim create)
  * ros_gz_bridge using config/gz_bridge.yaml (/clock, /cmd_vel, /odom, /tf,
    /joint_states, /imu, /scan, /camera/*, /head_camera/*)
  * ros2_control spawners for joint_state_broadcaster and the arm, gripper
    and head trajectory controllers

Examples:
  ros2 launch jupiterobot2_gazebo gazebo.launch.py
  ros2 launch jupiterobot2_gazebo gazebo.launch.py world:=robocup_2024
  ros2 launch jupiterobot2_gazebo gazebo.launch.py world:=/abs/path/my.sdf gui:=false
"""
import os

from ament_index_python.packages import get_package_prefix, get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            RegisterEventHandler, SetEnvironmentVariable)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

MESH_PACKAGES = (
    'jupiterobot2_description',
    'jupiterobot2_head_description',
    'jupiterobot2_arm_description',
)


def resource_path():
    """Directories Gazebo searches for model:// and package:// meshes and models."""
    gz_share = get_package_share_directory('jupiterobot2_gazebo')
    paths = [os.path.join(gz_share, 'gazebo_building'), os.path.join(gz_share, 'worlds')]
    for pkg in MESH_PACKAGES:
        paths.append(os.path.join(get_package_prefix(pkg), 'share'))
    for var in ('IGN_GAZEBO_RESOURCE_PATH', 'GZ_SIM_RESOURCE_PATH'):
        if os.environ.get(var):
            paths.append(os.environ[var])
    return os.pathsep.join(dict.fromkeys(paths))


def resolve_world(world):
    """Accept a world name from this package (with or without .sdf) or a path."""
    if os.path.isfile(world):
        return world
    worlds_dir = os.path.join(get_package_share_directory('jupiterobot2_gazebo'), 'worlds')
    for candidate in (world, world + '.sdf'):
        path = os.path.join(worlds_dir, candidate)
        if os.path.isfile(path):
            return path
    available = sorted(f[:-4] for f in os.listdir(worlds_dir) if f.endswith('.sdf'))
    raise RuntimeError(f"World '{world}' not found. Available: {', '.join(available)}")


def launch_gazebo(context):
    world = resolve_world(LaunchConfiguration('world').perform(context))
    gui = LaunchConfiguration('gui').perform(context).lower() in ('true', '1', 'yes')
    gz_args = f"-r -v {LaunchConfiguration('verbosity').perform(context)} "
    gz_args += ('' if gui else '-s ') + world
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(PathJoinSubstitution(
                [FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])),
            launch_arguments={'gz_args': gz_args}.items(),
        )
    ]


def generate_launch_description():
    pkg_gazebo = FindPackageShare('jupiterobot2_gazebo')

    robot_description = ParameterValue(
        Command(['xacro ', PathJoinSubstitution(
            [FindPackageShare('jupiterobot2_description'), 'urdf', 'jupiter2_pro.urdf.xacro'])]),
        value_type=str)

    res_path = resource_path()

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'jupiter2',
            '-x', LaunchConfiguration('x'),
            '-y', LaunchConfiguration('y'),
            '-z', LaunchConfiguration('z'),
            '-Y', LaunchConfiguration('yaw'),
        ],
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        output='screen',
        parameters=[{
            'config_file': PathJoinSubstitution([pkg_gazebo, 'config', 'gz_bridge.yaml']),
            'use_sim_time': True,
        }],
    )

    def spawner(name):
        return Node(
            package='controller_manager',
            executable='spawner',
            arguments=[name, '--controller-manager', '/controller_manager'],
            output='screen',
        )

    joint_state_broadcaster = spawner('joint_state_broadcaster')
    controllers = [spawner(c) for c in
                   ('arm_group_controller', 'gripper_group_controller', 'head_group_controller')]

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='empty',
                              description='World name in jupiterobot2_gazebo/worlds '
                                          '(empty, robocup_2024, robocup_2025, trial1_t2) or a path'),
        DeclareLaunchArgument('gui', default_value='true', description='Show the Gazebo GUI'),
        DeclareLaunchArgument('verbosity', default_value='1', description='Gazebo verbosity 0-4'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.05'),
        DeclareLaunchArgument('yaw', default_value='0.0'),

        # Fortress reads IGN_GAZEBO_RESOURCE_PATH; newer Gazebo reads GZ_SIM_RESOURCE_PATH
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH', res_path),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', res_path),

        OpaqueFunction(function=launch_gazebo),
        robot_state_publisher,
        bridge,
        spawn,
        # Start controllers only after the robot (and gz_ros2_control) exists
        RegisterEventHandler(OnProcessExit(target_action=spawn,
                                           on_exit=[joint_state_broadcaster])),
        RegisterEventHandler(OnProcessExit(target_action=joint_state_broadcaster,
                                           on_exit=controllers)),
    ])
