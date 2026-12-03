# jupiterobot2_vision

Camera-based perception nodes for Jupiter2: YOLOv8 object detection and MediaPipe Holistic tracking.

> The official ROS 1 equivalents are [jupiterobot2_vision_yolov5](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_vision/jupiterobot2_vision_yolov5) and [jupiterobot2_vision_mediapipe](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_vision/jupiterobot2_vision_mediapipe). This package is a new ROS 2 implementation using YOLOv8.

## Executables

| Script | Subscribes | Publishes | Description |
|--------|-----------|-----------|-------------|
| `yolo_node.py` | `/camera/color/image_raw` | `/yolo_result` | YOLOv8n (Ultralytics) detection. Uses CUDA if available. |
| `mediapipe_node.py` | `/image_raw` | `/mediapipe_result` | MediaPipe Holistic (face, hands and pose landmarks). |
| `experiment3.py` | `/camera/color/image_raw` | `/yolo_result` | YOLO node that also logs FPS, latency and CPU/GPU usage to TSV. |

`yolov8n.pt` is no longer stored in the repo. Ultralytics downloads it automatically the first time it runs. `experiment3.py` writes logs to a hard-coded path (`/home/ubuntu/fyp1/src/experiment_log`). Change `self.log_dir` before you use it.

## Usage

```bash
# Jupiter2 Astra camera
ros2 launch astra_camera astra.launch.xml
ros2 run jupiterobot2_vision yolo_node.py

# Laptop webcam
ros2 run v4l2_camera v4l2_camera_node
ros2 run jupiterobot2_vision mediapipe_node.py

ros2 run rqt_image_view rqt_image_view
```

## Dependencies

`rclpy`, `sensor_msgs`, `cv_bridge`, OpenCV. Python packages: `pip3 install ultralytics mediapipe torch psutil pynvml`.
Camera driver: [`ros2_astra_camera`](../ros2_astra_camera) or `v4l2_camera`.
