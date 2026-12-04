"""Jupiter Robot 2 on real hardware: base + LiDAR + scan filter + AMCL + Nav2 + RViz.

Launch-file version of robot_ins.sh. Differences:
  * All Nav2 servers run as components in ONE process (use_composition:=true):
    fewer processes and DDS participants, less CPU/RAM on the robot PC.
  * No fixed sleeps: lifecycle managers already wait for their nodes, and the
    costmaps wait for TF on activation.
  * Inflation override is a second params file, so it actually applies
    (also to the costmap sub-nodes).
  * Lifecycle managers use Nav2's standard names, so the RViz "Navigation 2"
    panel Startup/Pause buttons work.

Usage:
  ros2 launch jupiterobot2_navigation hardware_nav.launch.py
  # set 2D Pose Estimate in RViz, then press Startup in the Nav2 panel, or:
  ros2 service call /lifecycle_manager_navigation/manage_nodes \
      nav2_msgs/srv/ManageLifecycleNodes "{command: 0}"

  # robot always starts at the same pose (initial_pose set in override file):
  ros2 launch jupiterobot2_navigation hardware_nav.launch.py autostart_navigation:=true
"""
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, GroupAction, IncludeLaunchDescription,
                            SetEnvironmentVariable, UnsetEnvironmentVariable)
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

# (package, executable, component plugin, node name)
LOCALIZATION = [
    ('nav2_map_server', 'map_server', 'nav2_map_server::MapServer', 'map_server'),
    ('nav2_amcl', 'amcl', 'nav2_amcl::AmclNode', 'amcl'),
]
NAVIGATION = [
    ('nav2_collision_monitor', 'collision_monitor',
     'nav2_collision_monitor::CollisionMonitor', 'collision_monitor'),
    ('nav2_velocity_smoother', 'velocity_smoother',
     'nav2_velocity_smoother::VelocitySmoother', 'velocity_smoother'),
    ('nav2_planner', 'planner_server', 'nav2_planner::PlannerServer', 'planner_server'),
    ('nav2_controller', 'controller_server',
     'nav2_controller::ControllerServer', 'controller_server'),
    ('nav2_behaviors', 'behavior_server', 'behavior_server::BehaviorServer', 'behavior_server'),
    ('nav2_bt_navigator', 'bt_navigator', 'nav2_bt_navigator::BtNavigator', 'bt_navigator'),
]

# Velocity chain: controller/behaviors -> smoother -> collision monitor -> /cmd_vel -> base
REMAPS = {
    'controller_server': [('cmd_vel', '/nav2/cmd_vel')],
    'behavior_server': [('cmd_vel', '/nav2/cmd_vel')],
    'velocity_smoother': [('cmd_vel', '/nav2/cmd_vel'),
                          ('cmd_vel_smoothed', '/nav2/cmd_vel_smoothed')],
}


def generate_launch_description():
    home = EnvironmentVariable('HOME')
    ws = PathJoinSubstitution([home, 'robocup-training-2026'])
    nav_cfg = PathJoinSubstitution([ws, 'src', 'base_packages', 'home_edu_navigation', 'config'])

    map_yaml = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    override_file = LaunchConfiguration('override_file')
    use_composition = LaunchConfiguration('use_composition')
    log_level = LaunchConfiguration('log_level')

    def overrides(name):
        p = {'use_sim_time': False}
        if name == 'map_server':
            p['yaml_filename'] = map_yaml
        elif name == 'bt_navigator':
            p['wait_for_service_timeout'] = 10000
        elif name == 'collision_monitor':
            p.update({'cmd_vel_in_topic': '/nav2/cmd_vel_smoothed',
                      'cmd_vel_out_topic': '/cmd_vel',
                      'enable_stamped_cmd_vel': False,
                      'source_timeout': 0.5})
        return [params_file, override_file, p]

    def lifecycle_params(nodes, autostart):
        return [{'use_sim_time': False,
                 'autostart': autostart,
                 'node_names': [n[3] for n in nodes]}]

    managers = [
        ('lifecycle_manager_localization', lifecycle_params(LOCALIZATION, True)),
        ('lifecycle_manager_navigation', lifecycle_params(
            NAVIGATION, ParameterValue(LaunchConfiguration('autostart_navigation'),
                                       value_type=bool))),
    ]

    # ---- composed: one process for all of Nav2 -------------------------------
    composed = ComposableNodeContainer(
        condition=IfCondition(use_composition),
        name='nav2_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container_isolated',
        # Container gets the params files too: costmap sub-nodes created inside
        # planner/controller read their parameters from the process arguments.
        parameters=[params_file, override_file, {'use_sim_time': False}],
        arguments=['--ros-args', '--log-level', log_level],
        output='screen',
        composable_node_descriptions=[
            ComposableNode(package=pkg, plugin=plugin, name=name,
                           parameters=overrides(name), remappings=REMAPS.get(name, []))
            for pkg, _, plugin, name in LOCALIZATION + NAVIGATION
        ] + [
            ComposableNode(package='nav2_lifecycle_manager',
                           plugin='nav2_lifecycle_manager::LifecycleManager',
                           name=name, parameters=params)
            for name, params in managers
        ],
    )

    # ---- not composed: one process per node (easier to debug / respawn) -----
    separate = GroupAction(
        condition=UnlessCondition(use_composition),
        actions=[
            Node(package=pkg, executable=exe, name=name, output='screen',
                 parameters=overrides(name), remappings=REMAPS.get(name, []),
                 respawn=True, respawn_delay=2.0,
                 arguments=['--ros-args', '--log-level', log_level])
            for pkg, exe, _, name in LOCALIZATION + NAVIGATION
        ] + [
            Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
                 name=name, output='screen', parameters=params)
            for name, params in managers
        ],
    )

    bringup = FindPackageShare('jupiterobot2_bringup')
    hardware = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([bringup, 'launch', 'jupiter2_hardware.launch.py'])),
        launch_arguments={
            'model': LaunchConfiguration('model'),
            'base_port': LaunchConfiguration('base_port'),
            'lidar_port': LaunchConfiguration('lidar_port'),
            'lidar_driver': LaunchConfiguration('lidar_driver'),
            'lidar_baudrate': LaunchConfiguration('lidar_baudrate'),
            'rviz': 'false',
            'teleop': 'false',
            'use_sim_time': 'false',
        }.items(),
    )
    scan_filter = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([bringup, 'launch', 'jupiterobot2_scan_filter.launch.py'])))

    # Scoped group: env changes apply to RViz only (same as `env -u ...` in the script)
    rviz = GroupAction(
        scoped=True,
        condition=IfCondition(LaunchConfiguration('rviz')),
        actions=[
            UnsetEnvironmentVariable('LIBGL_ALWAYS_SOFTWARE'),
            UnsetEnvironmentVariable('QT_SCALE_FACTOR'),
            UnsetEnvironmentVariable('QT_AUTO_SCREEN_SCALE_FACTOR'),
            SetEnvironmentVariable('QT_QPA_PLATFORM', 'xcb'),
            SetEnvironmentVariable('QT_ENABLE_HIGHDPI_SCALING', '0'),
            SetEnvironmentVariable('QT_SCREEN_SCALE_FACTORS', '1'),
            Node(package='rviz2', executable='rviz2', name='rviz2', output='log',
                 arguments=['-d', LaunchConfiguration('rviz_config')]),
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=PathJoinSubstitution([ws, 'maps', 'M.yaml'])),
        DeclareLaunchArgument('params_file', default_value=PathJoinSubstitution(
            [nav_cfg, 'help_me_carry_lyrical_nav2.yaml'])),
        DeclareLaunchArgument('override_file', default_value=PathJoinSubstitution(
            [FindPackageShare('jupiterobot2_navigation'), 'config', 'inflation_override.yaml'])),
        DeclareLaunchArgument('rviz_config', default_value=PathJoinSubstitution(
            [nav_cfg, 'hmc_real_nav2.rviz'])),
        DeclareLaunchArgument('use_composition', default_value='true'),
        DeclareLaunchArgument('autostart_navigation', default_value='false',
                              description='false = wait for Startup after localising'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('log_level', default_value='info'),
        DeclareLaunchArgument('model', default_value='pro'),
        DeclareLaunchArgument('base_port', default_value='/dev/jupiter/base'),
        DeclareLaunchArgument('lidar_port', default_value='/dev/jupiter/lidar'),
        DeclareLaunchArgument('lidar_driver', default_value='sllidar_ros2'),
        DeclareLaunchArgument('lidar_baudrate', default_value='115200'),

        hardware,
        scan_filter,
        composed,
        separate,
        rviz,
    ])
