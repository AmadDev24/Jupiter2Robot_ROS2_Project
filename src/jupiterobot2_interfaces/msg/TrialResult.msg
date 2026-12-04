# Published by mission_server after every leg to the target location.
std_msgs/Header header
uint32 trial
string location
bool success
float32 duration_sec
float32 stt_latency_sec     # only non-zero on the trial started by voice
