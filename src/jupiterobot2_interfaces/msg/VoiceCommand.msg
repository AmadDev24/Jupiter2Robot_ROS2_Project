# One recognised utterance, published by an STT node (robot PC or Jetson).
# header.stamp = when the audio finished recording; subscribers on another
# machine can compute end-to-end latency as (now - header.stamp).
std_msgs/Header header
string text                 # lower-case transcript
float32 stt_latency_sec     # time spent inside the speech recogniser
