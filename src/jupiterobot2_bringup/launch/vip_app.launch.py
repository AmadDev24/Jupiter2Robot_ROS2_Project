"""Voice-driven navigation app (replaces running vip_manager_*.py by hand).

  Single machine, real robot:
    ros2 launch jupiterobot2_bringup vip_app.launch.py
  Simulation, 50-trial experiment:
    ros2 launch jupiterobot2_bringup vip_app.launch.py mode:=sim repetitions:=50 log_trials:=true
  Distributed (STT on the Jetson; same ROS_DOMAIN_ID on both machines):
    robot : ros2 launch jupiterobot2_bringup vip_app.launch.py run_stt:=false
    jetson: ros2 run jupiterobot2_voice stt_node
Nav2 must already be running (jupiterobot2_navigation navigation.launch.py).
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    mode = LaunchConfiguration('mode')
    use_sim_time = PythonExpression(["'", mode, "' == 'sim'"])
    config = PathJoinSubstitution([
        FindPackageShare('jupiterobot2_bringup'), 'config',
        ['mission_', mode, '.yaml'],
    ])
    common = [config, {'use_sim_time': ParameterValue(use_sim_time, value_type=bool)}]

    return LaunchDescription([
        DeclareLaunchArgument('mode', default_value='hardware', choices=['hardware', 'sim']),
        DeclareLaunchArgument('run_stt', default_value='true'),
        DeclareLaunchArgument('log_trials', default_value='false'),
        DeclareLaunchArgument('repetitions', default_value='1'),
        DeclareLaunchArgument('log_dir', default_value='~/jupiter_experiment_logs'),

        Node(package='jupiterobot2_voice', executable='tts_node', parameters=common),
        Node(package='jupiterobot2_voice', executable='stt_node', parameters=common,
             condition=IfCondition(LaunchConfiguration('run_stt'))),
        Node(package='jupiterobot2_mission', executable='mission_server', parameters=common,
             output='screen'),
        Node(package='jupiterobot2_mission', executable='voice_router', output='screen',
             parameters=common + [{'repetitions': ParameterValue(
                 LaunchConfiguration('repetitions'), value_type=int)}]),
        Node(package='jupiterobot2_experiments', executable='trial_logger',
             condition=IfCondition(LaunchConfiguration('log_trials')),
             parameters=common + [{'output_dir': LaunchConfiguration('log_dir'),
                                   'file_prefix': [mode, '_trials']}]),
    ])
