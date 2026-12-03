# jupiterobot2_gazebo

Gazebo Classic simulation for Jupiter2 under ROS 2: worlds, saved maps, SLAM configs and a keyboard teleop script.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_gazebo](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_gazebo)

## Launch files

| File | Description |
|------|-------------|
| `gazebo.launch.py` | Empty Gazebo + spawn `jupiter2`. Sets `GAZEBO_MODEL_PATH` for the description, head and arm meshes. |
| `gazebo_custom_world.launch.py` | Same, with a `world` argument (default `worlds/robocup_2024.world.xml`). |
| `gazebo_world.launch.py` | Same, with the default set to the empty Jupiter world. |
| `robocup_2024.launch.py`, `robocup_2025.launch.py` | Open the RoboCup arena worlds. |
| `jupiterobot2_world.launch` | Python launch file (despite the extension) that spawns the robot with a `model` argument. |
| `slam.launch.py` / `slam_rviz.launch.py` | `slam_toolbox` online async mapping + `robot_localization` EKF (+ RViz2). |
| `slam_no_odom.launch.py` / `slam_no_odom_rviz.launch.py` | `slam_toolbox` mapping without wheel odometry (`config/mapper_params_no_odom.yaml`). |
| `hector_slam.launch.py` | `hector_mapping` + RViz2. |
| `nav_standalone.launch.py` | Nav2 `bringup_launch.py` on `maps/trial_1.yaml` + RViz2. |
| `rviz.launch.py` | RViz2 only. |

## Other contents

- `worlds/`: `jupiter.world`, `jupiter_empty.world`, `robocup_2024.world.xml`, `robocup_2025.world.xml`, `trial1_t2.world.xml`
- `gazebo_building/`: RoboCup 2024/2025 building models used by the worlds
- `maps/`: saved occupancy maps (`.pgm` + `.yaml`) for simulation and the real lab
- `config/`: `slam_toolbox` params, `ekf.yaml`, `controllers.yaml` (ros2_control)
- `scripts/custom_teleop.py`: keyboard teleop publishing `cmd_vel`

## Usage

```bash
# Simulation in a custom world
ros2 launch jupiterobot2_gazebo gazebo_custom_world.launch.py
ros2 run jupiterobot2_gazebo custom_teleop.py

# Mapping
ros2 launch jupiterobot2_gazebo slam_rviz.launch.py
ros2 run nav2_map_server map_saver_cli -f ~/my_map

# Navigation on a saved map
ros2 launch nav2_bringup bringup_launch.py use_sim_time:=True \
  map:=$(ros2 pkg prefix jupiterobot2_gazebo)/share/jupiterobot2_gazebo/maps/robocup_map.yaml
```

Some launch files and world references still use absolute paths from the original machine (`/home/ubuntu/fyp1/...`). Update them if your workspace is somewhere else.

## Dependencies

`gazebo_ros`, `gazebo_ros2_control`, `ros2_controllers`, `slam_toolbox`, `robot_localization`, `nav2_bringup`, `nav2_map_server`, `rviz2`, `jupiterobot2_description`.
