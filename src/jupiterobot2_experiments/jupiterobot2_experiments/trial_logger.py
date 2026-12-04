"""Write every ``mission/trial_result`` to a TSV file, with CPU and RAM usage.

Logging is now a subscriber, so the mission code stays free of file I/O and
experiments can be switched on or off from launch. Same columns as the old
TSVs plus ``success``, so failed trials are recorded instead of silently retried.
For full replay, also run: ros2 bag record /mission/trial_result /voice_command
"""
import csv
from datetime import datetime
import os

import psutil
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from jupiterobot2_interfaces.msg import TrialResult

HEADER = ['timestamp', 'trial_no', 'location', 'success', 'cpu_%', 'ram_%',
          'time_taken_sec', 'stt_latency_sec']


class TrialLogger(Node):

    def __init__(self):
        super().__init__('trial_logger')
        self.declare_parameter('output_dir', '~/jupiter_experiment_logs')
        self.declare_parameter('file_prefix', 'trials')

        out_dir = os.path.expanduser(self.get_parameter('output_dir').value)
        os.makedirs(out_dir, exist_ok=True)
        name = f'{self.get_parameter("file_prefix").value}_{datetime.now():%Y%m%d_%H%M%S}.tsv'
        self._path = os.path.join(out_dir, name)
        with open(self._path, 'w', newline='') as f:
            csv.writer(f, delimiter='\t').writerow(HEADER)

        psutil.cpu_percent()  # first call always returns 0.0; prime it
        self.create_subscription(TrialResult, 'mission/trial_result', self._on_trial, 10)
        self.get_logger().info(f'Logging trials to {self._path}')

    def _on_trial(self, msg):
        row = [
            datetime.now().strftime('%H:%M:%S'), msg.trial, msg.location, int(msg.success),
            psutil.cpu_percent(), psutil.virtual_memory().percent,
            round(msg.duration_sec, 3), round(msg.stt_latency_sec, 3),
        ]
        with open(self._path, 'a', newline='') as f:
            csv.writer(f, delimiter='\t').writerow(row)


def main(args=None):
    rclpy.init(args=args)
    node = TrialLogger()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
