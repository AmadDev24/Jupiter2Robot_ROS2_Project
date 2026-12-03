# jupiterobot2_description

URDF/Xacro model of the full Jupiter2 robot (TurtleBot3-based mobile base + head + arm), ported to ROS 2 Humble, with Gazebo Fortress simulation elements.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_description](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_description)

## Contents

| Path | Description |
|------|-------------|
| `urdf/jupiter2_pro.urdf.xacro` | Main robot model (base + head + arm + Astra Pro camera). Used by every launch file in this workspace. |
| `urdf/jupiter2_lite.urdf.xacro` | Lite variant (base only). |
| `urdf/jupiter2_gazebo.xacro` | Gazebo **Fortress** elements: DiffDrive and JointStatePublisher systems, `gz_ros2_control`, IMU, GPU lidar, Astra RGB-D and head cameras. |
| `urdf/astra_pro_camera.urdf.xacro` | Orbbec Astra Pro camera macro. |
| `urdf/common_properties.xacro` | Shared materials/colours. |
| `meshes/` | STL/DAE meshes. |
| `rviz/pro.rviz`, `rviz/lite.rviz` | RViz configs. |
| `launch/display.launch.py` | RViz2 + `robot_state_publisher` + `joint_state_publisher_gui`. |
| `config/gz_ros2_controllers.yaml` | ros2_control controllers used in simulation (joint_state_broadcaster, arm, gripper, head). |

The model includes `jupiterobot2_head_description` and `jupiterobot2_arm_description`, so build those too.

## Usage

```bash
# View the model in RViz2 with joint sliders
ros2 launch jupiterobot2_description display.launch.py

# Simulation (Gazebo Fortress): see jupiterobot2_gazebo
ros2 launch jupiterobot2_gazebo gazebo.launch.py
```

## Dependencies

`xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`, `jupiterobot2_head_description`, `jupiterobot2_arm_description`.
