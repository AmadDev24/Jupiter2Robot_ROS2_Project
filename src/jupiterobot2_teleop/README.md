# jupiterobot2_teleop

Keyboard and joystick teleoperation for Jupiter2, ported to ROS 2 Humble.

> Ported from the official ROS 1 package: [jupiterobot/jupiterobot2 › jupiterobot2_teleop](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_teleop)

## Executables

| Executable | Source | Description |
|------------|--------|-------------|
| `teleop_keyboard` | `src/teleop_keyboard.py` | Keyboard control of `cmd_vel`. Max 0.26 m/s linear, 1.82 rad/s angular. |
| `joystick_teleop` | `src/joystick_teleop.cpp` | Gamepad control of the base, arm, gripper and head. |

### Keyboard keys

```
        w
   a    s    d
        x
w/x : increase/decrease linear velocity
a/d : increase/decrease angular velocity
space, s : stop
```

### Joystick topics

- Subscribes: `joy` (`sensor_msgs/Joy`)
- Publishes: `cmd_vel` (`geometry_msgs/Twist`); `arm1_joint/command` … `arm4_joint/command`, `gripper_joint/command`, `head_joint/command` (`std_msgs/Float64`); `capture_command` (`std_msgs/String`)

A deadman button must be held to drive. Face buttons and the D-pad move the arm joints. Back and Start move the head. The left trigger sets a preset arm pose.

## Usage

```bash
ros2 launch jupiterobot2_teleop keyboard_teleop.launch.py
ros2 launch jupiterobot2_teleop joystick_teleop.launch.py   # also starts joy_node
```

## Dependencies

`rclcpp`, `rclpy`, `geometry_msgs`, `sensor_msgs`, `std_msgs`, `joy`.
