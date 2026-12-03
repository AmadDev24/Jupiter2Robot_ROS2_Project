# jupiterobot2_behavior

Behaviour trees for Jupiter2 tasks, built with [py_trees](https://github.com/splintered-reality/py_trees) and [py_trees_ros](https://github.com/splintered-reality/py_trees_ros) (Humble release 2.2.x). They tie together Nav2, the voice nodes and the battery monitor, replacing long hard-coded mission scripts.

## Trees

### `voice_delivery` (default)

```
Voice Delivery  (Sequence, memory)
├── Ask                    -> "Where should I go? Say bedroom, home, ..."
└── Try delivery  (Selector)
    ├── Deliver  (Sequence)
    │   ├── Listen for location   wait on /voice_commands, match a known location
    │   ├── Confirm               -> "Going to the kitchen."
    │   ├── Drive                 Nav2 navigate_to_pose
    │   └── Arrived               -> "I have arrived at the kitchen."
    └── Apologise                 -> "Sorry, I could not do that. Please try again."
```

The tree loops forever. A timeout, an unknown word or a failed navigation all lead to the apology, then the robot asks again.

### `patrol`

```
Patrol  (Selector, re-evaluated every tick)
├── Low battery: go home  (Sequence, no memory)
│   ├── Battery low?   (Inverter of BatteryOk on /battery_state)
│   └── Return and charge: announce -> drive home -> announce -> wait
└── Patrol route  (Sequence)
    └── Visit <location> ... for each entry in patrol_route
```

When the battery drops below the threshold, the current Nav2 goal is cancelled and the robot drives home. It waits there until the battery is OK again, then restarts the route. If no `/battery_state` messages are received (for example in simulation), the battery counts as OK.

## Configuration

| File | Content |
|------|---------|
| `config/locations.yaml` | Named poses in the `map` frame (`x`, `y`, `yaw` in degrees) plus spoken **aliases**. Values are from the experiment notes. Re-measure them on your map. |
| `config/behavior.yaml` | `tree`, `tick_period_ms`, `patrol_route`, `voice_timeout_s`, `nav_timeout_s`, `battery_min_percent`, `battery_min_voltage` |

To read a pose for `locations.yaml`, click **2D Goal Pose** in RViz and run `ros2 topic echo /goal_pose --once`.

## Topics and actions

| Interface | Type | Used by |
|-----------|------|---------|
| `/voice_commands` (sub) | `std_msgs/String` | WaitForVoiceCommand. Published by `jupiterobot2_voice` STT nodes. |
| `/speech_output` (pub) | `std_msgs/String` | Speak. Spoken by `jupiterobot2_voice/tts_node.py`. |
| `/battery_state` (sub) | `sensor_msgs/BatteryState` | BatteryOk. Published by `turtlebot3_node`. |
| `navigate_to_pose` (action client) | `nav2_msgs/NavigateToPose` | NavigateToLocation |

## Usage

```bash
sudo apt install ros-humble-py-trees ros-humble-py-trees-ros

# 1. Robot (or simulation) + Nav2 with a map
ros2 launch jupiterobot2_bringup jupiterobot2_bringup.launch.py
ros2 launch nav2_bringup bringup_launch.py map:=<your_map>.yaml

# 2. Voice (for voice_delivery)
ros2 run jupiterobot2_voice stt_node.py
ros2 run jupiterobot2_voice tts_node.py

# 3. Behaviour tree
ros2 launch jupiterobot2_behavior behavior.launch.py                # voice_delivery
ros2 launch jupiterobot2_behavior behavior.launch.py tree:=patrol
ros2 launch jupiterobot2_behavior behavior.launch.py use_sim_time:=true   # in Gazebo

# Watch the tree live
py-trees-tree-watcher
```

To test the voice tree without a microphone:

```bash
ros2 topic pub --once /voice_commands std_msgs/String "data: 'go to the kitchen'"
```

## Tests

`test/test_locations.py` covers location loading, spoken-sentence matching and the yaw → quaternion conversion:

```bash
colcon test --packages-select jupiterobot2_behavior && colcon test-result --verbose
```

## Adding a behaviour

Subclass `py_trees.behaviour.Behaviour` in `behaviours.py`. Get the ROS node in `setup(self, **kwargs)` via `kwargs['node']`, then return `SUCCESS`, `FAILURE` or `RUNNING` from `update()`. Add the behaviour to a tree in `trees.py`, and register a new tree name in `build()`.
