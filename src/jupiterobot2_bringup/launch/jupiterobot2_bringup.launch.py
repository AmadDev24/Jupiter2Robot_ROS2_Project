import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # 1. Define Launch Configurations (Arguments)
    multi_robot_name = LaunchConfiguration('multi_robot_name')
    set_lidar_frame_id = LaunchConfiguration('set_lidar_frame_id')
    model = LaunchConfiguration('model')
    opencr_port = LaunchConfiguration('opencr_port')
    lidar_port = LaunchConfiguration('lidar_port')

    # 2. Locate the required packages
    jupiter_bringup_dir = FindPackageShare('jupiterobot2_bringup')
    jupiter_desc_dir = FindPackageShare('jupiterobot2_description')

    # 3. Setup Robot State Publisher (Translates description.launch.xml)
    urdf_path = PathJoinSubstitution([jupiter_desc_dir, 'urdf', 'jupiter2_pro.urdf.xacro'])
    
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': Command(['xacro ', urdf_path])
        }]
    )

    # 4. Include the Core Base Launch
    core_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([jupiter_bringup_dir, 'launch', 'jupiterobot2_core.launch.py'])
        ),
        launch_arguments={'opencr_port': opencr_port}.items()
    )

    # 5. Include the Lidar Launch
    lidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([jupiter_bringup_dir, 'launch', 'jupiterobot2_lidar.launch.py'])
        ),
        launch_arguments={
            'lidar_port': lidar_port,
            'set_lidar_frame_id': set_lidar_frame_id,
        }.items()
    )

    # 6. Return the full description (Fixed!)
    return LaunchDescription([
        DeclareLaunchArgument('multi_robot_name', default_value=''),
        DeclareLaunchArgument('set_lidar_frame_id', default_value='base_scan'),
        DeclareLaunchArgument('model', default_value='pro'),
        # Fixed device names from tools/udev/setup_udev_rules.sh
        DeclareLaunchArgument('opencr_port', default_value='/dev/opencr'),
        DeclareLaunchArgument('lidar_port', default_value='/dev/rplidar'),
        
        rsp_node,
        core_launch,
        lidar_launch
    ])