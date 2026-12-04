"""Voice router: ``voice_command`` topic -> ``run_mission`` action goals.

Speech in, robot behaviour out. It works the same whether the STT node runs
on this PC or on the Jetson, because both publish the same message.
Saying a stop word cancels the running mission (it no longer kills the process).
"""
import rclpy
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from jupiterobot2_interfaces.action import RunMission
from jupiterobot2_interfaces.msg import VoiceCommand

from .locations import contains_any, match_location


class VoiceRouter(Node):

    def __init__(self):
        super().__init__('voice_router')
        self.declare_parameter('location_names', ['home'])
        self.declare_parameter('home', 'home')
        self.declare_parameter('repetitions', 1)
        self.declare_parameter('dwell_sec', 3.0)
        self.declare_parameter('return_home', True)
        self.declare_parameter('stop_words', ['stop', 'cancel', 'done', 'kill'])

        self._client = ActionClient(self, RunMission, 'run_mission')
        self._goal_handle = None
        self.create_subscription(VoiceCommand, 'voice_command', self._on_voice, 10)

    def _on_voice(self, msg):
        text = msg.text
        if contains_any(text, self.get_parameter('stop_words').value):
            if self._goal_handle is not None:
                self.get_logger().info('Stop word heard: cancelling mission.')
                self._goal_handle.cancel_goal_async()
            return

        location = match_location(text, self.get_parameter('location_names').value)
        if location is None:
            return
        if self._goal_handle is not None:
            self.get_logger().info(f'Ignoring "{text}": a mission is already running.')
            return
        if not self._client.server_is_ready():
            self.get_logger().warning('mission_server is not running.')
            return

        going_home = location == self.get_parameter('home').value
        goal = RunMission.Goal()
        goal.location = location
        goal.repetitions = 1 if going_home else self.get_parameter('repetitions').value
        goal.dwell_sec = self.get_parameter('dwell_sec').value
        goal.return_home = False if going_home else self.get_parameter('return_home').value
        goal.stt_latency_sec = msg.stt_latency_sec

        self.get_logger().info(f'"{text}" -> {location} x{goal.repetitions}')
        self._client.send_goal_async(goal).add_done_callback(self._on_goal_response)

    def _on_goal_response(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().warning('Mission goal rejected.')
            return
        self._goal_handle = handle
        handle.get_result_async().add_done_callback(self._on_result)

    def _on_result(self, future):
        self.get_logger().info(f'Mission finished: {future.result().result.message}')
        self._goal_handle = None


def main(args=None):
    rclpy.init(args=args)
    node = VoiceRouter()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
