# Fixed USB device names (udev)

After you install these rules, the robot's USB devices always get the same names. You no longer need `sudo chmod 666 /dev/ttyUSB0` after every boot, and plugging things in a different order no longer swaps the lidar and the servo ports.

| Symlink | Device | USB ID |
|---------|--------|--------|
| `/dev/opencr` | OpenCR board (base motors, IMU) | `0483:5740` |
| `/dev/rplidar` | RPLIDAR (CP210x adapter) | `10c4:ea60` |
| `/dev/dynamixel` | U2D2 / USB2Dynamixel (arm + head servos). Latency timer is set to 1 ms | `0403:6014`, `0403:6001` |
| `/dev/astra_pro`, `/dev/astrauvc`, … | Orbbec Astra camera (rules from `ros2_astra_camera`) | `2bc5:*` |

## Install (on the robot)

```bash
cd ~/fyp1
./tools/udev/setup_udev_rules.sh list          # see what is plugged in
sudo ./tools/udev/setup_udev_rules.sh install  # write the rules, reload udev
./tools/udev/setup_udev_rules.sh check         # confirm /dev/opencr, /dev/rplidar, /dev/dynamixel
```

Log out and back in once so the `dialout` group membership applies.

### Remembering physical ports (`--by-port`)

If two devices use the same USB chip (for example, a second CP210x adapter), matching by USB ID alone can't tell them apart. Plug everything in where it will stay, then run:

```bash
sudo ./tools/udev/setup_udev_rules.sh install --by-port
```

This saves the physical USB socket (`ID_PATH`) each device uses right now. After that, each device must stay in that socket. Devices that are not connected when you run it fall back to USB-ID matching.

Run `./tools/udev/setup_udev_rules.sh install --dry-run` to preview the rules, and `sudo ./tools/udev/setup_udev_rules.sh uninstall` to remove them.

## Launch files

`jupiterobot2_bringup` now uses these names by default. You can override them if the rules are not installed:

```bash
ros2 launch jupiterobot2_bringup jupiterobot2_bringup.launch.py opencr_port:=/dev/ttyACM0 lidar_port:=/dev/ttyUSB1
```

If you see a different USB ID in `list` (for example, a different lidar adapter), edit the `DEVICES` table at the top of the script.
