# Jupiter2 improvement roadmap (ROS 2 Humble)

Recommended plugins and repositories for upgrading the robot, ordered by impact. Everything listed has a Humble release or branch (checked December 2026). Prefer `apt` packages where one exists; clone into `src/` only when you need source changes.

## 0. Done

- **Fixed device names with udev**: `/dev/opencr`, `/dev/rplidar`, `/dev/dynamixel` plus the Astra rules. See [tools/udev](../tools/udev/README.md). The bringup launch files now use these names.
- **Behaviour trees**: [`jupiterobot2_behavior`](../src/jupiterobot2_behavior/README.md) (py_trees_ros), with `voice_delivery` and battery-aware `patrol` trees.
- **Foxglove bridge + rosbag2 MCAP recording profiles**: [`jupiterobot2_tools`](../src/jupiterobot2_tools/README.md).
- **Gazebo Classic → Fortress**: [`jupiterobot2_gazebo`](../src/jupiterobot2_gazebo/README.md) uses `ros_gz` + `gz_ros2_control`. The worlds were converted with [`tools/gazebo/classic_to_fortress_world.py`](../tools/gazebo/classic_to_fortress_world.py).

## 1. Navigation (Nav2)

You currently run `nav2_bringup` with its **default** `nav2_params.yaml`, which uses generic TurtleBot3-sized defaults (`robot_radius: 0.22`). A Jupiter2-specific params file is the biggest easy win.

| Upgrade | Why | Source |
|---------|-----|--------|
| **Own `nav2_params.yaml`** in a new `jupiterobot2_navigation/config/` | Correct robot footprint (the arm and head stick out beyond the Burger base), inflation radius, speed limits | [navigation2 (humble)](https://github.com/ros-navigation/navigation2/tree/humble) · [Nav2 tuning guide](https://docs.nav2.org/tuning/index.html) |
| **MPPI controller** (`nav2_mppi_controller`) or **Regulated Pure Pursuit** | Smoother, more predictable motion than the default DWB in tight rooms | included in `ros-humble-navigation2` · [MPPI docs](https://docs.nav2.org/configuration/packages/configuring-mppic.html) |
| **Smac Planner 2D / Hybrid-A\*** | Better paths in narrow indoor spaces than NavFn | included in `ros-humble-navigation2` |
| **Collision Monitor** | Hard safety stop/slowdown zones around the robot, independent of the planner | included in `ros-humble-navigation2` · [docs](https://docs.nav2.org/configuration/packages/configuring-collision-monitor.html) |
| **Keepout / speed filter masks** | Mark no-go areas and slow zones on your saved maps | [Nav2 costmap filters tutorial](https://docs.nav2.org/tutorials/docs/navigation2_with_keepout_filter.html) |
| **Waypoint follower** + `nav2_simple_commander` | Replace the hard-coded goal scripts with named locations loaded from YAML | already used by `jupiterobot2_navigation` |
| **opennav_docking** | Autonomous return-to-charger, if you add a dock | [open-navigation/opennav_docking (humble)](https://github.com/open-navigation/opennav_docking/tree/humble) |

### Localization / mapping

| Upgrade | Why | Source |
|---------|-----|--------|
| **robot_localization EKF on the real robot** | Fuse OpenCR wheel odometry + IMU. `ekf.yaml` already exists in `jupiterobot2_gazebo/config` but only for simulation | `ros-humble-robot-localization` · [docs](https://docs.ros.org/en/humble/p/robot_localization/) |
| **slam_toolbox localization mode** | Alternative to AMCL using the serialized pose graph. Often more stable in rooms that change | [SteveMacenski/slam_toolbox (humble)](https://github.com/SteveMacenski/slam_toolbox/tree/humble) |
| **depthimage_to_laserscan** | Turns the Astra depth image into a second scan so the costmap sees tables and objects below or above the lidar plane | `ros-humble-depthimage-to-laserscan` · [repo](https://github.com/ros-perception/depthimage_to_laserscan) |

## 2. Vision

| Upgrade | Why | Source |
|---------|-----|--------|
| **yolo_ros** | Maintained ROS 2 wrapper for Ultralytics YOLO (v8 → v11/v12). Publishes standard `vision_msgs`-style detections, tracking, and **3D boxes using the Astra depth image**. Replaces the custom `yolo_node.py`, which only publishes an annotated image | [mgonzs13/yolo_ros](https://github.com/mgonzs13/yolo_ros) |
| **ultralytics_ros** | Lighter alternative wrapper | [Alpaca-zip/ultralytics_ros](https://github.com/Alpaca-zip/ultralytics_ros) |
| **vision_msgs** | Standard `Detection2DArray`/`Detection3DArray`, so other nodes (navigation, arm) can consume detections | `ros-humble-vision-msgs` · [repo](https://github.com/ros-perception/vision_msgs/tree/humble) |
| **TensorRT / Isaac ROS** (if running on the Jetson Orin Nano) | GPU-accelerated detection at much higher FPS. Use the Isaac ROS release that matches your JetPack (3.x for Humble) | [NVIDIA-ISAAC-ROS/isaac_ros_object_detection](https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_object_detection) |
| **OrbbecSDK_ROS2** | Orbbec's newer driver. Check its supported-device list for your Astra model before switching from `ros2_astra_camera` | [orbbec/OrbbecSDK_ROS2](https://github.com/orbbec/OrbbecSDK_ROS2) |
| **image_transport plugins** (`compressed`, `ffmpeg`) | Stream camera images laptop ↔ Jetson over Wi-Fi without saturating DDS | `ros-humble-image-transport-plugins` · [ffmpeg_image_transport](https://github.com/ros-misc-utilities/ffmpeg_image_transport) |

## 3. Arm and head (manipulation)

The arm and head use **Dynamixel AX-12 servos (Protocol 1.0)**. The ROBOTIS `dynamixel_hardware_interface` already in `src/` only ships model files for X/MX/P-series Protocol 2.0 servos and **has no AX-12 model**.

| Upgrade | Why | Source |
|---------|-----|--------|
| **dynamixel_hardware** (community `ros2_control` plugin) | Supports AX-12 through DynamixelWorkbench. Use it with `/dev/dynamixel` and the IDs in `jupiterobot2_bringup/config/jupiterobot2_arm_head.yaml` (arm 1–4, gripper 5, head 6) | [dynamixel-community/dynamixel_hardware (humble)](https://github.com/dynamixel-community/dynamixel_hardware/tree/humble) |
| **ros2_control + ros2_controllers** | `joint_trajectory_controller` for the arm, `forward_command_controller` for head/gripper. Already used in Gazebo (`controllers.yaml`) | `ros-humble-ros2-control ros-humble-ros2-controllers` |
| **MoveIt 2** | Motion planning for pick-and-place. Generate a `jupiterobot2_moveit_config` with the MoveIt Setup Assistant from `jupiter2_pro.urdf.xacro` | [moveit/moveit2 (humble)](https://github.com/moveit/moveit2/tree/humble) · [Setup Assistant tutorial](https://moveit.picknik.ai/humble/doc/examples/setup_assistant/setup_assistant_tutorial.html) |

## 4. Voice / HRI

| Upgrade | Why | Source |
|---------|-----|--------|
| **whisper_ros** | Offline speech recognition (whisper.cpp, GPU on Jetson). Removes the dependency on Google STT and internet | [mgonzs13/whisper_ros](https://github.com/mgonzs13/whisper_ros) |
| **Piper TTS** | Fast offline neural TTS to replace gTTS | [rhasspy/piper](https://github.com/rhasspy/piper) |
| **llama_ros** | Local LLM for turning free-form speech into robot commands | [mgonzs13/llama_ros (humble)](https://github.com/mgonzs13/llama_ros/tree/humble) |

## 5. Behaviour, tools, simulation

| Upgrade | Why | Source |
|---------|-----|--------|
| ~~Behaviour trees~~ **done** with `py_trees_ros`. Possible next step: BehaviorTree.CPP + Groot2 if you need C++ nodes or a graphical editor | Nav2 already uses BT.CPP internally | [BehaviorTree/BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP) · [py_trees_ros](https://github.com/splintered-reality/py_trees_ros) |
| ~~Foxglove bridge~~ **done** | Web-based visualisation and remote monitoring | [repo](https://github.com/foxglove/ros-foxglove-bridge) |
| ~~rosbag2 (mcap)~~ **done** | Record experiments as bags instead of TSV logs | [ros2/rosbag2](https://github.com/ros2/rosbag2/tree/humble) |
| ~~Gazebo Fortress via ros_gz~~ **done** | Gazebo Classic 11 reached end of life in January 2025 | [gazebosim/ros_gz (humble)](https://github.com/gazebosim/ros_gz/tree/humble) |
| **teleop_twist_joy** | Standard joystick → `cmd_vel` node. Keep the custom node only for arm/head buttons | `ros-humble-teleop-twist-joy` |

## Suggested order

1. ~~udev rules~~ → 2. own `nav2_params.yaml` + EKF on hardware → 3. `yolo_ros` with depth (works in Fortress too: the simulated Astra publishes the same topics) → 4. `dynamixel_hardware` + MoveIt 2 for the arm (Gazebo already runs the arm through `gz_ros2_control`) → 5. offline voice → 6. extend the behaviour trees with detection and grasping.
