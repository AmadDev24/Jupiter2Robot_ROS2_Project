from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # /dev/rplidar is created by tools/udev/setup_udev_rules.sh
    lidar_port = LaunchConfiguration('lidar_port')
    frame_id = LaunchConfiguration('set_lidar_frame_id')

    return LaunchDescription([
        DeclareLaunchArgument(
            'lidar_port', default_value='/dev/rplidar',
            description='RPLIDAR serial port (e.g. /dev/ttyUSB1 if udev rules are not installed)'),
        DeclareLaunchArgument('set_lidar_frame_id', default_value='base_scan'),
        Node(
            package='rplidar_ros',
            executable='rplidar_node',
            name='rplidar_node',
            parameters=[{
                'channel_type': 'serial',
                'serial_port': lidar_port,
                'serial_baudrate': 115200,
                'frame_id': frame_id,
                'inverted': False,
                'angle_compensate': True,
                'scan_mode': 'Sensitivity',     # prevents buffer overflow
            }],
            output='screen'
        )
    ])
