# latency_test

A small ament_python package that measures ROS 2 DDS round-trip latency between two machines (for example, a laptop and the Jupiter2 Jetson).

## Executables

| Executable | Description |
|------------|-------------|
| `latency_talker` | Publishes the current timestamp (`std_msgs/Float64`) on `latency_test`. |
| `latency_listener` | Subscribes to `latency_test`, logs per-message latency, elapsed time and CPU usage, and writes `latency_log.tsv` to the current directory. |

## Usage

Run on both machines:

```bash
export ROS_DOMAIN_ID=42
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
```

```bash
ros2 run latency_test latency_talker     # machine A
ros2 run latency_test latency_listener   # machine B
```

Both clocks must be synchronised (for example with chrony/NTP) for one-way latency to be meaningful.

## Dependencies

`rclpy`, `std_msgs`, `psutil`.
