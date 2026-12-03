# jupiterobot2_tools

Tools for monitoring and recording Jupiter2:

- **Foxglove bridge**: watch the robot live from a laptop or browser (3D view, camera, plots, logs, parameters). Upstream: [foxglove/ros-foxglove-bridge](https://github.com/foxglove/ros-foxglove-bridge) · [docs](https://docs.foxglove.dev/docs/connecting-to-data/ros-foxglove-bridge)
- **rosbag2 recording profiles**: record experiments as MCAP bags instead of ad-hoc TSV logs. Upstream: [ros2/rosbag2 (humble)](https://github.com/ros2/rosbag2/tree/humble)

```bash
sudo apt install ros-humble-foxglove-bridge ros-humble-rosbag2-storage-mcap
```

## Foxglove

```bash
ros2 launch jupiterobot2_tools foxglove.launch.py                  # on the robot
ros2 launch jupiterobot2_tools foxglove.launch.py use_sim_time:=true   # with Gazebo
ros2 launch jupiterobot2_tools foxglove.launch.py images:=false    # skip camera/point-cloud topics over Wi-Fi
```

Open the [Foxglove app](https://foxglove.dev/download) or https://app.foxglove.dev. Choose **Open connection → Foxglove WebSocket**, then enter `ws://<robot-ip>:8765`.

Useful panels:

| Panel | Topics |
|-------|--------|
| 3D | `/tf`, `/map`, `/scan`, `/plan`, `/global_costmap/costmap`, robot model from `/robot_description` |
| Image | `/camera/color/image_raw`, `/yolo_result`, `/head_camera/image_raw` |
| Plot | `/odom.twist.twist.linear.x`, `/battery_state.percentage` |
| Teleop | publishes `/cmd_vel` |
| Log | `/rosout` (includes the behaviour tree's feedback) |
| Publish | `/voice_commands`, to test the behaviour tree without a microphone |

Launch arguments: `port` (8765), `address` (0.0.0.0), `use_sim_time`, `images` (true).

## Recording (rosbag2 + MCAP)

```bash
ros2 launch jupiterobot2_tools record.launch.py                             # profile:=experiment
ros2 launch jupiterobot2_tools record.launch.py profile:=nav tag:=kitchen_trial3
ros2 launch jupiterobot2_tools record.launch.py profile:=perception max_duration_s:=60
ros2 launch jupiterobot2_tools record.launch.py profile:=experiment use_sim_time:=true
```

Stop with Ctrl-C. Bags go to `~/jupiter_bags/<profile>_<tag>_<date>_<time>/`.

| Profile | Content |
|---------|---------|
| `nav` | TF, odom, IMU, scan, cmd_vel, map, AMCL pose, plans, costmaps, Nav2 status |
| `perception` | TF, Astra colour/depth, head camera, YOLO/MediaPipe outputs (large) |
| `experiment` | nav essentials + `/voice_commands`, `/speech_output`, `/yolo_result`, `/latency_test`, behaviour tree log |
| `all_no_images` | every topic except images and point clouds |
| `all` | every topic |

Edit `config/record_profiles.yaml` to add your own profiles, or pass `profiles_file:=/path/to/file.yaml`.

| Argument | Default | Meaning |
|----------|---------|---------|
| `profile` | `experiment` | Profile name |
| `output_dir` | `~/jupiter_bags` | Where bags are written |
| `tag` | | Extra label in the bag name |
| `storage` | `mcap` | `mcap` or `sqlite3` |
| `max_size_mb` / `max_duration_s` | `0` | Split into several files |
| `use_sim_time` | `false` | Use `/clock` (simulation) |

### Using a bag

```bash
ros2 bag info ~/jupiter_bags/<bag>
ros2 bag play ~/jupiter_bags/<bag> --clock      # replay; run RViz/Nav2 with use_sim_time:=true
```

You can also open the `.mcap` file directly in Foxglove (File → Open local file). To analyse a bag in Python, use [`mcap-ros2-support`](https://pypi.org/project/mcap-ros2-support/) or `rosbag2_py`.
