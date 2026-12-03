"""py_trees behaviours for Jupiter2.

Each behaviour gets the shared ROS node in setup(**kwargs) from
py_trees_ros.trees.BehaviourTree.setup(node=...).

Blackboard keys:
  /target_location   name of the location to drive to (str)
  /heard_text        last recognised sentence (str)
"""
import math
import time

import py_trees
from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from sensor_msgs.msg import BatteryState
from std_msgs.msg import String

from .locations import LocationBook

TARGET_KEY = 'target_location'
HEARD_KEY = 'heard_text'


class _Fmt(dict):
    """str.format_map helper: leaves unknown {keys} untouched."""

    def __missing__(self, key):
        return '{' + key + '}'


class Speak(py_trees.behaviour.Behaviour):
    """Publish a sentence on /speech_output (spoken by jupiterobot2_voice tts_node).

    {target_location} and {heard_text} in the text are filled from the blackboard.
    """

    def __init__(self, name: str, text: str, topic: str = 'speech_output'):
        super().__init__(name)
        self.text = text
        self.topic = topic
        self.publisher = None
        self.bb = self.attach_blackboard_client(name)
        self.bb.register_key(TARGET_KEY, access=py_trees.common.Access.READ)
        self.bb.register_key(HEARD_KEY, access=py_trees.common.Access.READ)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.publisher = self.node.create_publisher(String, self.topic, 10)

    def update(self):
        values = _Fmt()
        for key in (TARGET_KEY, HEARD_KEY):
            if self.bb.exists(key):
                values[key] = self.bb.get(key)
        sentence = self.text.format_map(values)
        self.publisher.publish(String(data=sentence))
        self.feedback_message = sentence
        return py_trees.common.Status.SUCCESS


class WaitForVoiceCommand(py_trees.behaviour.Behaviour):
    """Wait for a sentence on /voice_commands that names a known location.

    SUCCESS: a location was recognised -> blackboard target_location
    FAILURE: timeout, or a sentence arrived that names no known location
    """

    def __init__(self, name: str, book: LocationBook, timeout_s: float = 20.0,
                 topic: str = 'voice_commands'):
        super().__init__(name)
        self.book = book
        self.timeout_s = timeout_s
        self.topic = topic
        self._last = None
        self._started = 0.0
        self.bb = self.attach_blackboard_client(name)
        self.bb.register_key(TARGET_KEY, access=py_trees.common.Access.WRITE)
        self.bb.register_key(HEARD_KEY, access=py_trees.common.Access.WRITE)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.node.create_subscription(String, self.topic, self._on_text, 10)

    def _on_text(self, msg):
        self._last = (time.monotonic(), msg.data)

    def initialise(self):
        self._started = time.monotonic()
        self._last = None
        self.feedback_message = f'listening on /{self.topic}'

    def update(self):
        if self._last is not None and self._last[0] >= self._started:
            heard = self._last[1]
            self.bb.set(HEARD_KEY, heard)
            location = self.book.match(heard)
            if location is None:
                self.feedback_message = f"no known location in '{heard}'"
                return py_trees.common.Status.FAILURE
            self.bb.set(TARGET_KEY, location.name)
            self.feedback_message = f"heard '{heard}' -> {location.name}"
            return py_trees.common.Status.SUCCESS
        if time.monotonic() - self._started > self.timeout_s:
            self.feedback_message = 'timed out waiting for a command'
            return py_trees.common.Status.FAILURE
        return py_trees.common.Status.RUNNING


class SetTarget(py_trees.behaviour.Behaviour):
    """Write a fixed location name to the blackboard (used by the patrol tree)."""

    def __init__(self, name: str, location: str):
        super().__init__(name)
        self.location = location
        self.bb = self.attach_blackboard_client(name)
        self.bb.register_key(TARGET_KEY, access=py_trees.common.Access.WRITE)

    def update(self):
        self.bb.set(TARGET_KEY, self.location)
        return py_trees.common.Status.SUCCESS


class NavigateToLocation(py_trees.behaviour.Behaviour):
    """Send the blackboard target_location to Nav2 (navigate_to_pose action).

    RUNNING while Nav2 drives, SUCCESS when the goal is reached, FAILURE if the
    goal is rejected, aborted, unknown or times out. If the tree interrupts this
    behaviour (e.g. low battery), the Nav2 goal is cancelled.
    """

    def __init__(self, name: str, book: LocationBook, timeout_s: float = 180.0,
                 action_name: str = 'navigate_to_pose'):
        super().__init__(name)
        self.book = book
        self.timeout_s = timeout_s
        self.action_name = action_name
        self.client = None
        self._goal_future = None
        self._goal_handle = None
        self._result_future = None
        self._started = 0.0
        self.bb = self.attach_blackboard_client(name)
        self.bb.register_key(TARGET_KEY, access=py_trees.common.Access.READ)

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.client = ActionClient(self.node, NavigateToPose, self.action_name)

    def initialise(self):
        self._goal_future = self._goal_handle = self._result_future = None
        self._started = time.monotonic()
        try:
            location = self.book.get(self.bb.get(TARGET_KEY))
        except KeyError as err:
            self.feedback_message = str(err)
            return
        if not self.client.server_is_ready():
            self.feedback_message = f'Nav2 action server /{self.action_name} not available'
            return
        goal = NavigateToPose.Goal()
        goal.pose = self._pose(location)
        self._goal_future = self.client.send_goal_async(goal)
        self.feedback_message = f'driving to {location.name}'

    def _pose(self, location):
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.node.get_clock().now().to_msg()
        pose.pose.position.x = location.x
        pose.pose.position.y = location.y
        qx, qy, qz, qw = location.quaternion()
        pose.pose.orientation.x = qx
        pose.pose.orientation.y = qy
        pose.pose.orientation.z = qz
        pose.pose.orientation.w = qw
        return pose

    def update(self):
        if self._goal_future is None:
            return py_trees.common.Status.FAILURE
        if time.monotonic() - self._started > self.timeout_s:
            self.feedback_message = 'navigation timed out'
            self._cancel()
            return py_trees.common.Status.FAILURE
        if self._goal_handle is None:
            if not self._goal_future.done():
                return py_trees.common.Status.RUNNING
            self._goal_handle = self._goal_future.result()
            if not self._goal_handle.accepted:
                self.feedback_message = 'goal rejected by Nav2'
                return py_trees.common.Status.FAILURE
            self._result_future = self._goal_handle.get_result_async()
        if not self._result_future.done():
            return py_trees.common.Status.RUNNING
        status = self._result_future.result().status
        if status == GoalStatus.STATUS_SUCCEEDED:
            self.feedback_message = 'arrived'
            return py_trees.common.Status.SUCCESS
        self.feedback_message = f'navigation failed (status {status})'
        return py_trees.common.Status.FAILURE

    def _cancel(self):
        if self._goal_handle is not None and self._goal_handle.accepted \
                and (self._result_future is None or not self._result_future.done()):
            self._goal_handle.cancel_goal_async()

    def terminate(self, new_status):
        if new_status == py_trees.common.Status.INVALID:
            self._cancel()


class BatteryOk(py_trees.behaviour.Behaviour):
    """SUCCESS while the battery is fine, FAILURE when it is low.

    Reads sensor_msgs/BatteryState from /battery_state (published by
    turtlebot3_node). Uses percentage when the driver provides it, otherwise
    voltage. With no message yet (e.g. in simulation) the battery counts as OK.
    """

    def __init__(self, name: str, min_percent: float = 20.0, min_voltage: float = 11.0,
                 topic: str = 'battery_state'):
        super().__init__(name)
        self.min_percent = min_percent
        self.min_voltage = min_voltage
        self.topic = topic
        self._state = None

    def setup(self, **kwargs):
        self.node = kwargs['node']
        self.node.create_subscription(BatteryState, self.topic, self._on_battery, 10)

    def _on_battery(self, msg):
        self._state = msg

    @staticmethod
    def _valid(value):
        return value is not None and not math.isnan(value) and value > 0.0

    def update(self):
        msg = self._state
        if msg is None:
            self.feedback_message = 'no battery data, assuming OK'
            return py_trees.common.Status.SUCCESS
        percent = msg.percentage * 100.0 if self._valid(msg.percentage) and msg.percentage <= 1.0 \
            else msg.percentage
        if self._valid(percent) and percent <= 100.0:
            ok = percent >= self.min_percent
            self.feedback_message = f'battery {percent:.0f}%'
        elif self._valid(msg.voltage):
            ok = msg.voltage >= self.min_voltage
            self.feedback_message = f'battery {msg.voltage:.2f} V'
        else:
            ok = True
            self.feedback_message = 'battery reading invalid, assuming OK'
        return py_trees.common.Status.SUCCESS if ok else py_trees.common.Status.FAILURE

