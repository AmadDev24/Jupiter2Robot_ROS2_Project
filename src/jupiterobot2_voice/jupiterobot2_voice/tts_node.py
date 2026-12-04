"""Text-to-speech as a service: ``speak`` (jupiterobot2_interfaces/Speak).

Audio playback is slow (network + mpg123). Putting it in its own node means
it can never freeze the navigation/mission executor the way the old
``speak()`` helper did. Callers should use ``call_async``.
"""
import hashlib
import os
import subprocess

from gtts import gTTS
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from jupiterobot2_interfaces.srv import Speak


class TtsNode(Node):

    def __init__(self):
        super().__init__('tts_node')
        self.declare_parameter('language', 'en')
        self.declare_parameter('player', 'mpg123')
        self.declare_parameter('cache_dir', os.path.expanduser('~/.cache/jupiterobot2_tts'))
        self.declare_parameter('playback_timeout_sec', 30.0)

        self._cache_dir = self.get_parameter('cache_dir').value
        os.makedirs(self._cache_dir, exist_ok=True)
        self.create_service(Speak, 'speak', self._on_speak)
        self.get_logger().info('TTS ready on service "speak".')

    def _audio_for(self, text):
        """Return a cached mp3 for ``text``, synthesising it once if needed."""
        lang = self.get_parameter('language').value
        key = hashlib.sha1(f'{lang}:{text}'.encode()).hexdigest()
        path = os.path.join(self._cache_dir, f'{key}.mp3')
        if not os.path.isfile(path):
            gTTS(text=text, lang=lang).save(path)
        return path

    def _on_speak(self, request, response):
        try:
            path = self._audio_for(request.text)
            subprocess.run(
                [self.get_parameter('player').value, '-q', path],
                check=True, timeout=self.get_parameter('playback_timeout_sec').value)
            response.success = True
        except Exception as e:  # network, missing player, timeout ...
            response.success = False
            response.message = str(e)
            self.get_logger().error(f'TTS failed: {e}')
        return response


def main(args=None):
    rclpy.init(args=args)
    node = TtsNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
