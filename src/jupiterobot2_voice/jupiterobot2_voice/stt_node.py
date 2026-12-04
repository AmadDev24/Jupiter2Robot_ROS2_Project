"""Speech-to-text: microphone -> ``voice_command`` (jupiterobot2_interfaces/VoiceCommand).

Runs unchanged on the robot PC or on the Jetson; only the launch differs.
It publishes *what was heard* and nothing else; deciding what it means is
the job of ``voice_router`` in jupiterobot2_mission.
"""
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
import speech_recognition as sr

from jupiterobot2_interfaces.msg import VoiceCommand


class SttNode(Node):

    def __init__(self):
        super().__init__('stt_node')
        self.declare_parameter('language', 'en-US')
        self.declare_parameter('ambient_calibration_sec', 2.0)
        self.declare_parameter('phrase_time_limit_sec', 5.0)
        self.declare_parameter('device_index', -1)  # -1 = system default mic

        self._language = self.get_parameter('language').value
        device_index = self.get_parameter('device_index').value

        self._pub = self.create_publisher(VoiceCommand, 'voice_command', 10)

        self._recognizer = sr.Recognizer()
        self._mic = sr.Microphone(device_index=None if device_index < 0 else device_index)
        with self._mic as source:
            self._recognizer.adjust_for_ambient_noise(
                source, duration=self.get_parameter('ambient_calibration_sec').value)

        # speech_recognition owns this thread; we only publish from it.
        self._stop_listening = self._recognizer.listen_in_background(
            self._mic, self._on_audio,
            phrase_time_limit=self.get_parameter('phrase_time_limit_sec').value)
        self.get_logger().info('Listening for voice commands.')

    def _on_audio(self, recognizer, audio):
        stamp = self.get_clock().now()
        t0 = time.monotonic()
        try:
            text = recognizer.recognize_google(audio, language=self._language)
        except sr.UnknownValueError:
            return
        except sr.RequestError as e:
            self.get_logger().warning(f'STT service unavailable: {e}')
            return

        msg = VoiceCommand()
        msg.header.stamp = stamp.to_msg()
        msg.header.frame_id = 'microphone'
        msg.text = text.lower()
        msg.stt_latency_sec = time.monotonic() - t0
        self._pub.publish(msg)
        self.get_logger().info(f'Heard "{msg.text}" ({msg.stt_latency_sec:.2f}s)')

    def destroy_node(self):
        self._stop_listening(wait_for_stop=False)
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = SttNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
