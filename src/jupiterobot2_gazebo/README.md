# jupiterobot2_gazebo

Simulation of Jupiter2 in **Gazebo Fortress** (Ignition Gazebo 6), the Gazebo release officially paired with ROS 2 Humble, plus saved maps and SLAM/Nav2 launch files.

> Migrated from Gazebo Classic 11, which reached end of life in January 2025. The original ROS 1 package is [jupiterobot/jupiterobot2 › jupiterobot2_gazebo](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_gazebo).
> Upstream docs: [ros_gz (humble)](https://github.com/gazebosim/ros_gz/tree/humble) · [gz_ros2_control (humble)](https://github.com/ros-controls/gz_ros2_control/tree/humble) · [Gazebo Fortress](https://gazebosim.org/docs/fortress)

## Install

```bash
sudo apt install ros-humble-ros-gz ros-humble-gz-ros2-control \
  ros-humble-ros2-controllers ros-humble-controller-manager
```

## Launch files

| File | Description |
|------|-------------|
| `gazebo.launch.py` | **Main entry point.** Starts Fortress, `robot_state_publisher`, spawns `jupiter2`, starts `ros_gz_bridge` (`config/gz_bridge.yaml`) and the ros2_control spawners (joint_state_broadcaster, arm, gripper and head controllers). |
| `gazebo_custom_world.launch.py` | `gazebo.launch.py` with `world:=robocup_2024` (kept so older commands still work). |
| `robocup_2024.launch.py`, `robocup_2025.launch.py` | `gazebo.launch.py` with that arena. |
| `slam.launch.py` / `slam_rviz.launch.py` | `slam_toolbox` online async mapping + `robot_localization` EKF (+ RViz2). |
| `slam_no_odom.launch.py` / `slam_no_odom_rviz.launch.py` | `slam_toolbox` without wheel odometry. |
| `hector_slam.launch.py` | `hector_mapping` + RViz2. |
| `nav_standalone.launch.py` | Nav2 `bringup_launch.py` on `maps/trial_1.yaml` + RViz2. |
| `rviz.launch.py` | RViz2 only. |

Arguments of `gazebo.launch.py`:

| Argument | Default | Meaning |
|----------|---------|---------|
| `world` | `empty` | `empty`, `robocup_2024`, `robocup_2025`, `trial1_t2`, or a path to an `.sdf` file |
| `gui` | `true` | `false` runs the server only (headless) |
| `x`, `y`, `z`, `yaw` | `0`, `0`, `0.05`, `0` | Spawn pose |
| `verbosity` | `1` | Gazebo log level 0–4 |

## ROS ↔ Gazebo topics (`config/gz_bridge.yaml`)

The ROS names match the real robot, so Nav2, SLAM, vision and the behaviour trees work unchanged.

| ROS 2 topic | Direction | Source in simulation |
|-------------|-----------|----------------------|
| `/clock` | GZ → ROS | simulation time |
| `/cmd_vel` | ROS → GZ | DiffDrive system |
| `/odom`, `/tf` (odom → base_footprint) | GZ → ROS | DiffDrive system |
| `/joint_states` | GZ → ROS | wheels (JointStatePublisher) + arm/head (`joint_state_broadcaster`) |
| `/imu` | GZ → ROS | IMU sensor on `imu_link` |
| `/scan` | GZ → ROS | GPU lidar on `base_scan` (360 samples, 5.5 Hz, 12 m) |
| `/camera/color/image_raw`, `/camera/color/camera_info`, `/camera/depth/image_raw`, `/camera/depth/points` | GZ → ROS | Astra Pro RGB-D camera (same names as the real `astra_camera` driver) |
| `/head_camera/image_raw`, `/head_camera/camera_info` | GZ → ROS | Head camera |

The arm, gripper and head are driven by `gz_ros2_control`. Controllers are defined in `jupiterobot2_description/config/gz_ros2_controllers.yaml`:

```bash
ros2 control list_controllers
ros2 action send_goal /head_group_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  "{trajectory: {joint_names: [head_joint], points: [{positions: [0.5], time_from_start: {sec: 1}}]}}"
```

## Other contents

- `worlds/`: Fortress SDF worlds `empty.sdf`, `robocup_2024.sdf`, `robocup_2025.sdf`, `trial1_t2.sdf`
- `gazebo_building/`: RoboCup 2024/2025 building models (on the resource path, usable as `model://Robocup_2024`)
- `maps/`: saved occupancy maps (`.pgm` + `.yaml`)
- `config/`: `gz_bridge.yaml`, `slam_toolbox` params, `ekf.yaml`
- `scripts/custom_teleop.py`: keyboard teleop publishing `cmd_vel`

### Migration notes

- The worlds were converted from the Classic `.world` files with [`tools/gazebo/classic_to_fortress_world.py`](../../tools/gazebo/classic_to_fortress_world.py):
  - Model poses saved in the Classic `<state>` block were applied, so the arenas still line up with the saved maps.
  - The copy of the robot saved inside the RoboCup worlds was removed. The robot is spawned at launch instead.
  - Classic `Gazebo/*` materials became plain colours.
  - The Fortress systems (physics, sensors with ogre2, IMU, etc.) were added.
- Use the same script for any other Classic world: `tools/gazebo/classic_to_fortress_world.py old.world new.sdf`.
- If `slam_rviz.launch.py` runs the EKF with `publish_tf: true`, two nodes publish odom → base TF: the EKF and the DiffDrive system. This was already the case with Classic. Set `publish_tf: false` in `config/ekf.yaml`, or remove `/tf` from the bridge, if you see TF jitter.

## Usage

```bash
# Simulation
ros2 launch jupiterobot2_gazebo gazebo.launch.py world:=robocup_2024
ros2 run jupiterobot2_gazebo custom_teleop.py

# Mapping
ros2 launch jupiterobot2_gazebo slam_rviz.launch.py
ros2 run nav2_map_server map_saver_cli -f ~/my_map

# Navigation on a saved map
ros2 launch nav2_bringup bringup_launch.py use_sim_time:=True \
  map:=$(ros2 pkg prefix jupiterobot2_gazebo)/share/jupiterobot2_gazebo/maps/robocup_map.yaml
```

If the robot meshes appear missing, make sure the workspace is sourced. The launch file adds the description packages to `IGN_GAZEBO_RESOURCE_PATH` automatically.
