"""Mission server: ``run_mission`` action -> Nav2 ``navigate_to_pose``.

Replaces vip_manager_{hardware,simulation,spare,demo,move,basic_move}.py.
What differed between those copies (coordinates, repetitions, dwell time)
is now parameters or goal fields.

Parameters (see jupiterobot2_bringup/config/mission_*.yaml):
  frame_id         str       frame the locations are expressed in (map)
  home             str       name of the home location
  location_names   str[]     names to load
  locations.<name> double[]  [x, y, yaw_deg]
  announce         bool      speak progress through the tts_node service
"""
import rclpy
from rclpy.action import ActionClient, ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.task import Future

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose

from jupiterobot2_interfaces.action import RunMission
from jupiterobot2_interfaces.msg import TrialResult
from jupiterobot2_interfaces.srv import Speak

from .locations import spoken_name, yaw_to_quaternion


class MissionServer(Node):

    def __init__(self):
        super().__init__('mission_server')
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('home', 'home')
        self.declare_parameter('location_names', ['home'])
        self.declare_parameter('announce', True)

        self._frame_id = self.get_parameter('frame_id').value
        self._home = self.get_parameter('home').value
        self._locations = self._load_locations()
        if self._home not in self._locations:
            raise RuntimeError(f'home location "{self._home}" is not in location_names')

        self._cb = ReentrantCallbackGroup()
        self._busy = False
        self._active_nav = None

        self._nav = ActionClient(self, NavigateToPose, 'navigate_to_pose',
                                 callback_group=self._cb)
        self._speak = self.create_client(Speak, 'speak', callback_group=self._cb)
        self._trial_pub = self.create_publisher(TrialResult, 'mission/trial_result', 10)

        self._server = ActionServer(
            self, RunMission, 'run_mission',
            execute_callback=self._execute,
            goal_callback=self._on_goal,
            cancel_callback=self._on_cancel,
            callback_group=self._cb)

        self.get_logger().info(
            f'Mission server ready. Locations: {", ".join(self._locations)}')

    # ------------------------------------------------------------------ setup
    def _load_locations(self):
        locations = {}
        for name in self.get_parameter('location_names').value:
            param = f'locations.{name}'
            self.declare_parameter(param, [0.0, 0.0, 0.0])
            x, y, yaw = self.get_parameter(param).value
            locations[name] = (float(x), float(y), float(yaw))
        return locations

    def _pose(self, name):
        x, y, yaw = self._locations[name]
        pose = PoseStamped()
        pose.header.frame_id = self._frame_id
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = x
        pose.pose.position.y = y
        (pose.pose.orientation.x, pose.pose.orientation.y,
         pose.pose.orientation.z, pose.pose.orientation.w) = yaw_to_quaternion(yaw)
        return pose

    # --------------------------------------------------------- action server
    def _on_goal(self, goal):
        if self._busy:
            self.get_logger().warning('Rejecting goal: a mission is already running.')
            return GoalResponse.REJECT
        if goal.location not in self._locations:
            self.get_logger().warning(f'Rejecting goal: unknown location "{goal.location}".')
            return GoalResponse.REJECT
        if not self._nav.server_is_ready():
            self.get_logger().warning('Rejecting goal: Nav2 navigate_to_pose is not up.')
            return GoalResponse.REJECT
        self._busy = True
        return GoalResponse.ACCEPT

    def _on_cancel(self, _goal_handle):
        if self._active_nav is not None:
            self._active_nav.cancel_goal_async()
        return CancelResponse.ACCEPT

    async def _execute(self, goal_handle):
        goal = goal_handle.request
        reps = max(1, goal.repetitions)
        result = RunMission.Result()
        place = spoken_name(goal.location)
        self._say(f'Going to the {place}.' if reps == 1 else
                  f'Starting {reps} trials to the {place}.')
        try:
            for trial in range(1, reps + 1):
                if goal_handle.is_cancel_requested:
                    break

                start = self.get_clock().now()
                ok = await self._navigate(goal.location, goal_handle, trial, 'to_target')
                duration = (self.get_clock().now() - start).nanoseconds / 1e9
                self._publish_trial(trial, goal.location, ok, duration,
                                    goal.stt_latency_sec if trial == 1 else 0.0)
                if ok:
                    result.succeeded += 1
                else:
                    result.failed += 1
                    self.get_logger().error(f'Trial {trial}: navigation to {goal.location} failed.')

                if goal_handle.is_cancel_requested:
                    break
                goal_handle.publish_feedback(
                    RunMission.Feedback(trial=trial, phase='dwell', distance_remaining=0.0))
                await self._sleep(goal.dwell_sec)

                if goal.return_home and goal.location != self._home:
                    await self._navigate(self._home, goal_handle, trial, 'to_home')

            result.message = f'{result.succeeded}/{reps} succeeded'
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self._say('Mission cancelled.')
            elif result.failed == 0:
                goal_handle.succeed()
                self._say(f'Finished. Arrived at the {place}.' if reps == 1 else
                          f'Finished {reps} trials for the {place}.')
            else:
                goal_handle.abort()
                self._say(f'Finished with {result.failed} failures.')
            return result
        finally:
            self._busy = False

    # --------------------------------------------------------------- helpers
    async def _navigate(self, location, mission_handle, trial, phase):
        """Send one NavigateToPose goal and await it. Returns True on success."""
        nav_goal = NavigateToPose.Goal()
        nav_goal.pose = self._pose(location)

        def relay_feedback(msg):
            mission_handle.publish_feedback(RunMission.Feedback(
                trial=trial, phase=phase,
                distance_remaining=msg.feedback.distance_remaining))

        nav_handle = await self._nav.send_goal_async(nav_goal, feedback_callback=relay_feedback)
        if not nav_handle.accepted:
            return False
        self._active_nav = nav_handle
        try:
            nav_result = await nav_handle.get_result_async()
        finally:
            self._active_nav = None
        return nav_result.status == GoalStatus.STATUS_SUCCEEDED

    async def _sleep(self, seconds):
        """Non-blocking sleep for coroutine callbacks (no time.sleep in ROS callbacks)."""
        if seconds <= 0.0:
            return
        done = Future()

        def fire():
            timer.cancel()
            done.set_result(None)

        timer = self.create_timer(seconds, fire, callback_group=self._cb)
        await done
        self.destroy_timer(timer)

    def _publish_trial(self, trial, location, ok, duration, stt_latency):
        msg = TrialResult()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.trial = trial
        msg.location = location
        msg.success = ok
        msg.duration_sec = duration
        msg.stt_latency_sec = stt_latency
        self._trial_pub.publish(msg)

    def _say(self, text):
        """Fire-and-forget speech; never blocks navigation."""
        if self.get_parameter('announce').value and self._speak.service_is_ready():
            self._speak.call_async(Speak.Request(text=text))


def main(args=None):
    rclpy.init(args=args)
    node = MissionServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
