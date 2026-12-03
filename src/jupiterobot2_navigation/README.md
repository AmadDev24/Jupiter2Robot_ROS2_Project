# jupiterobot2_navigation

Nav2 goal-sending scripts for Jupiter2. Uses `nav2_simple_commander` (`BasicNavigator`).

> The official ROS 1 package of the same name is a different, move_base-based implementation: [jupiterobot/jupiterobot2 › jupiterobot2_navigation](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_navigation)

## Executables

| Script | Description |
|--------|-------------|
| `single_point.py` | Sets the initial pose to (0, 0) and drives to one hard-coded goal. |
| `multiple_points.py` | Runs a sequence: Point A → Home → Point B → Home. Prints the result of each leg. |
| `trial.py` | Repeated multi-goal trials (for experiments). |

## Launch

`launch/navigation.launch.py` starts Nav2 `bringup_launch.py` with the default `nav2_params.yaml` and `jupiterobot2_gazebo/maps/robocup_map.yaml`.

## Usage

```bash
# 1. Start the robot or simulation, plus Nav2 with a map
ros2 launch jupiterobot2_gazebo gazebo_custom_world.launch.py
ros2 launch nav2_bringup bringup_launch.py use_sim_time:=True map:=<path>/robocup_map.yaml
ros2 run rviz2 rviz2

# 2. Send goals
ros2 run jupiterobot2_navigation single_point.py
ros2 run jupiterobot2_navigation multiple_points.py
```

Goal coordinates are hard-coded in each script. Edit them to match your map.

## Dependencies

`rclpy`, `geometry_msgs`, `nav2_msgs`, `nav2_simple_commander` (`sudo apt install ros-humble-nav2-simple-commander`), `nav2_bringup`.
