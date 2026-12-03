# jupiterobot2_bringup

Starts the real Jupiter2 robot under ROS 2 Humble: robot model, TurtleBot3/OpenCR base driver and RPLIDAR.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_bringup](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_bringup)

## Launch files

| File | What it starts |
|------|----------------|
| `launch/jupiterobot2_bringup.launch.py` | Everything below plus `robot_state_publisher` with `jupiter2_pro.urdf.xacro`. |
| `launch/jupiterobot2_core.launch.py` | `turtlebot3_node/turtlebot3_ros` on `/dev/opencr` (OpenCR board) with the TurtleBot3 `burger.yaml` params. Publishes `odom` → `base_footprint` TF. |
| `launch/jupiterobot2_lidar.launch.py` | `rplidar_ros/rplidar_node` on `/dev/rplidar`, 115200 baud, frame `base_scan`, `Sensitivity` scan mode. |

Launch arguments of `jupiterobot2_bringup.launch.py`: `multi_robot_name` (default `''`), `set_lidar_frame_id` (default `base_scan`), `model` (default `pro`), `opencr_port` (default `/dev/opencr`), `lidar_port` (default `/dev/rplidar`).

`config/jupiterobot2_arm_head.yaml` lists the Dynamixel servo IDs and limits for the arm, gripper and head joints. It is in the ROS 1 `dynamixel_controllers` format. Use it as a reference.

## Usage

Install the udev rules once so the ports always get the same names (see [tools/udev](../../tools/udev/README.md)):

```bash
sudo ./tools/udev/setup_udev_rules.sh install
ros2 launch jupiterobot2_bringup jupiterobot2_bringup.launch.py
```

Without the rules, pass the raw ports instead:

```bash
sudo chmod 666 /dev/ttyUSB* /dev/ttyACM0
ros2 launch jupiterobot2_bringup jupiterobot2_bringup.launch.py opencr_port:=/dev/ttyACM0 lidar_port:=/dev/ttyUSB1
```

> **Note:** the lidar launch uses the `rplidar_ros` package (`sudo apt install ros-humble-rplidar-ros`). This workspace also includes [`sllidar_ros2`](../sllidar_ros2), which provides `sllidar_node` and can be used instead.

## Dependencies

`robot_state_publisher`, `xacro`, `turtlebot3_node` / `turtlebot3_bringup` (`ros-humble-turtlebot3-bringup`), `rplidar_ros`, `jupiterobot2_description`.
OpenCR firmware for the base is in [`opencr_update/`](../../opencr_update).
