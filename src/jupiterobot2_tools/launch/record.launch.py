"""Record a rosbag2 (MCAP by default) using a profile from config/record_profiles.yaml.

  ros2 launch jupiterobot2_tools record.launch.py                       # profile:=experiment
  ros2 launch jupiterobot2_tools record.launch.py profile:=nav
  ros2 launch jupiterobot2_tools record.launch.py profile:=perception max_duration_s:=60
  ros2 launch jupiterobot2_tools record.launch.py tag:=kitchen_trial3 use_sim_time:=true

Bags are written to <output_dir>/<profile>_<tag>_<YYYYmmdd_HHMMSS>/. Stop with Ctrl-C.
Replay:   ros2 bag play <bag_dir> --clock
Inspect:  ros2 bag info <bag_dir>   (or open the .mcap file in Foxglove)
"""
import os
import re
from datetime import datetime

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, LogInfo, OpaqueFunction
from launch.substitutions import LaunchConfiguration

TRUE = ('true', '1', 'yes')


def load_profiles(path):
    with open(path) as f:
        profiles = (yaml.safe_load(f) or {}).get('profiles') or {}
    if not profiles:
        raise RuntimeError(f'no profiles in {path}')
    return profiles


def build_command(profile_name, profile, output_dir, tag='', storage='mcap',
                  max_size_mb=0, max_duration_s=0, use_sim_time=False, now=None):
    """Return (bag_path, argv) for `ros2 bag record` (Humble flags)."""
    stamp = (now or datetime.now()).strftime('%Y%m%d_%H%M%S')
    safe_tag = re.sub(r'[^A-Za-z0-9_-]+', '_', tag).strip('_')
    name = '_'.join(p for p in (profile_name, safe_tag, stamp) if p)
    bag_path = os.path.join(os.path.expanduser(output_dir), name)

    cmd = ['ros2', 'bag', 'record', '-o', bag_path, '-s', storage]
    if max_size_mb and int(max_size_mb) > 0:
        cmd += ['-b', str(int(max_size_mb) * 1024 * 1024)]
    if max_duration_s and int(max_duration_s) > 0:
        cmd += ['-d', str(int(max_duration_s))]
    if use_sim_time:
        cmd.append('--use-sim-time')

    if profile.get('all'):
        cmd.append('-a')
        if profile.get('exclude'):
            cmd += ['-x', profile['exclude']]
    else:
        topics = profile.get('topics') or []
        if not topics:
            raise RuntimeError(f"profile '{profile_name}' has no topics and all is not true")
        # Explicit topics are picked up when they appear. --include-unpublished-topics
        # is not used: it subscribes with default QoS and would miss latched
        # topics such as /tf_static and /map.
        cmd += list(topics)
    return bag_path, cmd


def record(context):
    cfg = LaunchConfiguration
    profiles_file = cfg('profiles_file').perform(context)
    profile_name = cfg('profile').perform(context)
    profiles = load_profiles(profiles_file)
    if profile_name not in profiles:
        raise RuntimeError(
            f"unknown profile '{profile_name}'. Available: {', '.join(sorted(profiles))}")

    output_dir = os.path.expanduser(cfg('output_dir').perform(context))
    os.makedirs(output_dir, exist_ok=True)
    bag_path, cmd = build_command(
        profile_name, profiles[profile_name], output_dir,
        tag=cfg('tag').perform(context),
        storage=cfg('storage').perform(context),
        max_size_mb=int(cfg('max_size_mb').perform(context)),
        max_duration_s=int(cfg('max_duration_s').perform(context)),
        use_sim_time=cfg('use_sim_time').perform(context).lower() in TRUE,
    )
    return [
        LogInfo(msg=f"Recording profile '{profile_name}' to {bag_path}"),
        ExecuteProcess(cmd=cmd, output='screen'),
    ]


def generate_launch_description():
    default_profiles = os.path.join(
        get_package_share_directory('jupiterobot2_tools'), 'config', 'record_profiles.yaml')
    return LaunchDescription([
        DeclareLaunchArgument('profile', default_value='experiment',
                              description='nav | perception | experiment | all_no_images | all'),
        DeclareLaunchArgument('profiles_file', default_value=default_profiles),
        DeclareLaunchArgument('output_dir', default_value='~/jupiter_bags'),
        DeclareLaunchArgument('tag', default_value='',
                              description='Extra label in the bag name, e.g. kitchen_trial3'),
        DeclareLaunchArgument('storage', default_value='mcap',
                              description='mcap (needs ros-humble-rosbag2-storage-mcap) or sqlite3'),
        DeclareLaunchArgument('max_size_mb', default_value='0',
                              description='Split the bag every N MB (0 = never)'),
        DeclareLaunchArgument('max_duration_s', default_value='0',
                              description='Split the bag every N seconds (0 = never)'),
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        OpaqueFunction(function=record),
    ])
