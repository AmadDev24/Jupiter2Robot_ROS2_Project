# jupiterobot2_description

URDF/Xacro model of the full Jupiter2 robot (TurtleBot3-based mobile base + head + arm), ported to ROS 2 Humble.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_description](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_description)

## Contents

| Path | Description |
|------|-------------|
| `urdf/jupiter2_pro.urdf.xacro` | Main robot model (base + head + arm + Astra Pro camera). Used by every launch file in this workspace. |
| `urdf/jupiter2_lite.urdf.xacro` | Lite variant (base only). |
| `urdf/jupiter2_gazebo.xacro` | Gazebo plugins for the base: diff drive (`libgazebo_ros_diff_drive.so`), IMU and 2D lidar ray sensor. |
| `urdf/jupiter2_gazebo_multi_camera.xacro` | Extra Gazebo sensor definitions (camera). |
| `urdf/astra_pro_camera.urdf.xacro` | Orbbec Astra Pro camera macro. |
| `urdf/common_properties.xacro` | Shared materials/colours. |
| `meshes/` | STL/DAE meshes. |
| `rviz/pro.rviz`, `rviz/lite.rviz` | RViz configs. |
| `launch/display.launch.py` | RViz2 + `robot_state_publisher` + `joint_state_publisher_gui`. |
| `launch/gazebo.launch.py` | Empty Gazebo world and spawns the robot. |

The model includes `jupiterobot2_head_description` and `jupiterobot2_arm_description`, so build those too.

## Usage

```bash
# View the model in RViz2 with joint sliders
ros2 launch jupiterobot2_description display.launch.py

# Spawn in an empty Gazebo world
ros2 launch jupiterobot2_description gazebo.launch.py
```

## Dependencies

`xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`, `gazebo_ros`, `jupiterobot2_head_description`, `jupiterobot2_arm_description`.
