# jupiterobot2_head_description

URDF/Xacro model of the Jupiter2 pan head and top camera, ported to ROS 2.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_head/jupiterobot2_head_description](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_head/jupiterobot2_head_description)

## Contents

| Path | Description |
|------|-------------|
| `urdf/jupiterobot2_head.urdf.xacro` | Entry point included by `jupiterobot2_description`. |
| `urdf/jupiterobot2_head.xacro` | Head link and `head_joint`. |
| `urdf/camera_top.urdf.xacro` | Head-mounted camera. |
| `urdf/jupiterobot2_head_gazebo.xacro` | `ros2_control` interface (head_joint) for `gz_ros2_control` in Gazebo Fortress. |
| `urdf/head_hardware.xacro` | `ros2_control` hardware definition for the head servo. |
| `meshes/` | Head meshes. |

## Usage

This package has no launch files. `jupiter2_pro.urdf.xacro` includes it. The head servo is Dynamixel ID 6 (`jupiterobot2_bringup/config/jupiterobot2_arm_head.yaml`).

## Dependencies

`xacro`; for the real hardware, `ros2_control` and [`dynamixel_hardware_interface`](../dynamixel_hardware_interface).
