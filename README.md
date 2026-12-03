# Jupiter2Robot ROS 2 Workspace

A ROS 2 Humble workspace for the **Jupiter2** service robot (TurtleBot3/OpenCR base, 4-DOF Dynamixel arm, pan head, Astra camera, RPLIDAR). It covers the robot model, real-hardware bringup, Gazebo Fortress simulation, SLAM/Nav2, behaviour trees, teleoperation, vision, voice, Foxglove monitoring and rosbag2 recording.

The `jupiterobot2_*` packages are ROS 2 ports or rewrites of the official ROS 1 packages at [jupiterobot/jupiterobot2](https://github.com/jupiterobot/jupiterobot2).

## Repository layout

```
.
├── src/                    # colcon workspace source
├── opencr_update/          # OpenCR firmware + flashing tool (TurtleBot3 base)
├── tools/udev/             # Fixed USB device names (/dev/opencr, /dev/rplidar, /dev/dynamixel)
├── tools/gazebo/           # Gazebo Classic -> Fortress world converter
├── docs/IMPROVEMENTS.md    # Upgrade roadmap: Nav2, vision, manipulation, voice
├── basic_syntac            # Command cheat sheet and development notes
└── README.md
```

## Packages

### Jupiter2 packages (this repo)

| Package | Description | Docs | Upstream (ROS 1) |
|---------|-------------|------|------------------|
| `jupiterobot2_description` | Full robot URDF/Xacro, RViz/Gazebo display launch | [README](src/jupiterobot2_description/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_description) |
| `jupiterobot2_arm_description` | Arm + gripper URDF | [README](src/jupiterobot2_arm_description/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_arm/jupiterobot2_arm_description) |
| `jupiterobot2_head_description` | Head + camera URDF | [README](src/jupiterobot2_head_description/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_head/jupiterobot2_head_description) |
| `jupiterobot2_bringup` | Real-robot bringup (OpenCR base, lidar, robot_state_publisher) | [README](src/jupiterobot2_bringup/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_bringup) |
| `jupiterobot2_gazebo` | Gazebo **Fortress** simulation, worlds, maps, SLAM configs | [README](src/jupiterobot2_gazebo/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_gazebo) |
| `jupiterobot2_navigation` | Nav2 goal scripts (`nav2_simple_commander`) | [README](src/jupiterobot2_navigation/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_navigation) |
| `jupiterobot2_teleop` | Keyboard and joystick teleop | [README](src/jupiterobot2_teleop/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_teleop) |
| `jupiterobot2_vision` | YOLOv8 and MediaPipe nodes | [README](src/jupiterobot2_vision/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_vision) |
| `jupiterobot2_voice` | Speech-to-text / text-to-speech nodes | [README](src/jupiterobot2_voice/README.md) | [link](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_voice) |
| `jupiterobot2_behavior` | Behaviour trees (py_trees_ros): voice delivery, battery-aware patrol | [README](src/jupiterobot2_behavior/README.md) | none |
| `jupiterobot2_tools` | Foxglove bridge + rosbag2 (MCAP) recording profiles | [README](src/jupiterobot2_tools/README.md) | none |
| `latency_test` | DDS latency measurement tool | [README](src/latency_test/README.md) | none |

### Hardware drivers and wrappers (git submodules)

These are third-party packages, pinned as submodules. Their own GitHub documentation is the reference.

| Package | Used for | Branch @ pinned commit | Documentation |
|---------|----------|------------------------|---------------|
| `dynamixel_hardware_interface` | `ros2_control` hardware interface for the arm/head Dynamixel servos | `humble` @ `103f061` | [ROBOTIS-GIT/dynamixel_hardware_interface](https://github.com/ROBOTIS-GIT/dynamixel_hardware_interface/tree/103f0616abf846127445ad7e456983effe66d005#readme) |
| `dynamixel_interfaces` | Messages/services used by `dynamixel_hardware_interface` | `humble` @ `9e2ea84` | [ROBOTIS-GIT/dynamixel_interfaces](https://github.com/ROBOTIS-GIT/dynamixel_interfaces/tree/9e2ea841be6396ce820e9c1545d9487c42879158#readme) |
| `ros2_astra_camera` (`astra_camera`, `astra_camera_msgs`) | Orbbec Astra Pro RGB-D camera driver | `master` @ `f7e71d9` | [orbbec/ros2_astra_camera](https://github.com/orbbec/ros2_astra_camera/tree/f7e71d9ce806e788cb48d8580aac2c778fba4214#readme) |
| `sllidar_ros2` | Slamtec RPLIDAR driver | `main` @ `3430009` | [Slamtec/sllidar_ros2](https://github.com/Slamtec/sllidar_ros2/tree/34300099fadfc772965962dec837bf436706188f#readme) |

`opencr_update/` holds the ROBOTIS OpenCR firmware tool for the TurtleBot3 base. See [opencr_update/README.md](opencr_update/README.md) and the [ROBOTIS e-Manual (OpenCR setup)](https://emanual.robotis.com/docs/en/platform/turtlebot3/opencr_setup/).

## Setup

Requirements: Ubuntu 22.04 and [ROS 2 Humble](https://docs.ros.org/en/humble/Installation.html).

```bash
git clone --recursive https://github.com/AmadDev24/Jupiter2Robot_ROS2_Project.git ~/fyp1
cd ~/fyp1
# If you cloned without --recursive:
git submodule update --init --recursive

sudo apt install ros-humble-ros-gz ros-humble-gz-ros2-control ros-humble-ros2-control \
  ros-humble-ros2-controllers ros-humble-navigation2 ros-humble-nav2-bringup \
  ros-humble-py-trees-ros ros-humble-foxglove-bridge ros-humble-rosbag2-storage-mcap \
  ros-humble-nav2-simple-commander ros-humble-slam-toolbox ros-humble-robot-localization \
  ros-humble-turtlebot3-bringup ros-humble-turtlebot3-msgs ros-humble-rplidar-ros \
  ros-humble-joy ros-humble-xacro ros-humble-joint-state-publisher-gui
rosdep install --from-paths src --ignore-src -r -y

colcon build --symlink-install
source install/setup.bash
```

The Astra camera driver needs extra system libraries and udev rules. Follow its [README](https://github.com/orbbec/ros2_astra_camera/tree/f7e71d9ce806e788cb48d8580aac2c778fba4214#readme) before building.

## Quick start

```bash
# Model in RViz
ros2 launch jupiterobot2_description display.launch.py

# Simulation (Gazebo Fortress)
ros2 launch jupiterobot2_gazebo gazebo.launch.py world:=robocup_2024
ros2 launch jupiterobot2_teleop keyboard_teleop.launch.py

# Monitoring and recording
ros2 launch jupiterobot2_tools foxglove.launch.py          # then connect to ws://<robot-ip>:8765
ros2 launch jupiterobot2_tools record.launch.py profile:=experiment

# Behaviour tree (needs Nav2 running with a map)
ros2 launch jupiterobot2_behavior behavior.launch.py tree:=patrol

# Real robot (install udev rules once: sudo ./tools/udev/setup_udev_rules.sh install)
ros2 launch jupiterobot2_bringup jupiterobot2_bringup.launch.py
```

See [`basic_syntac`](basic_syntac) for the full command cheat sheet (SLAM, Nav2, vision, voice, multi-machine DDS).

## Improvements

See [docs/IMPROVEMENTS.md](docs/IMPROVEMENTS.md) for recommended plugins and repositories (Nav2 tuning, YOLO/depth vision, MoveIt 2, offline voice).

## Author

Ululazmi Sarif
