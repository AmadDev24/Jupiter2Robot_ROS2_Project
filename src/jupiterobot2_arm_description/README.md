# jupiterobot2_arm_description

URDF/Xacro model of the Jupiter2 4-DOF arm and gripper (Dynamixel servos), ported to ROS 2.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_arm/jupiterobot2_arm_description](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_arm/jupiterobot2_arm_description)

## Contents

| Path | Description |
|------|-------------|
| `urdf/jupiterobot2_arm.urdf.xacro` | Entry point included by `jupiterobot2_description`. |
| `urdf/jupiterobot2_arm.xacro` | Arm links and joints (`arm1_joint` … `arm4_joint`). |
| `urdf/jupiterobot2_gripper.xacro` | Gripper (`gripper_joint`). |
| `urdf/jupiterobot2_arm_gazebo.xacro` | `ros2_control` interfaces (arm1–4, gripper) for `gz_ros2_control` in Gazebo Fortress. |
| `urdf/arm_hardware.xacro` | `ros2_control` hardware definition for the real servos. |
| `meshes/` | Arm meshes. |

## Usage

This package has no launch files. `jupiterobot2_description/urdf/jupiter2_pro.urdf.xacro` includes it:

```xml
<xacro:include filename="$(find jupiterobot2_arm_description)/urdf/jupiterobot2_arm.urdf.xacro"/>
```

Servo IDs (from `jupiterobot2_bringup/config/jupiterobot2_arm_head.yaml`): arm1–arm4 → ID 1–4, gripper → ID 5.

## Dependencies

`xacro`; for the real hardware, `ros2_control` and [`dynamixel_hardware_interface`](../dynamixel_hardware_interface).
