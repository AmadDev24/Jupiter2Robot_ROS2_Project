# jupiterobot2_voice

Speech recognition and text-to-speech nodes for Jupiter2.

> The official ROS 1 equivalents are [jupiterobot2_voice_ps](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_voice/jupiterobot2_voice_ps) (PocketSphinx) and [jupiterobot2_voice_xf](https://github.com/jupiterobot/jupiterobot2/tree/main/jupiterobot2_voice/jupiterobot2_voice_xf) (iFlytek). This package is a new ROS 2 implementation using `SpeechRecognition` and gTTS.

## Executables

| Script | Topics | Description |
|--------|--------|-------------|
| `stt_node.py` | pub `voice_commands` (`std_msgs/String`) | Listens on the microphone and publishes the recognised text. |
| `backgroud_stt.py` | pub `voice_commands` | Continuous background listener. Run it on a laptop and echo `/voice_commands` on the robot (Jetson). |
| `tts_node.py` | sub `speech_output` (`std_msgs/String`) | Speaks incoming text with Google TTS. |
| `voice_node.py` | pub `voice_commands` | Combined listen + speak demo. |

## Usage

```bash
ros2 run jupiterobot2_voice stt_node.py
ros2 run jupiterobot2_voice tts_node.py
ros2 topic pub --once /speech_output std_msgs/String "data: 'Hello'"
```

Google STT and gTTS need an internet connection.

## Dependencies

`rclpy`, `std_msgs`. Python packages: `pip3 install SpeechRecognition gTTS pyaudio`. Audio player: `mpg123` or similar.
