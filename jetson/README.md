# Jetson: RealSense IMU → pitch → UART

`imu_read.py` reads the Intel RealSense D435i accelerometer and gyroscope, estimates pitch with a complementary filter, prints it, and sends it to the STM32 over a serial port as `"<pitch>\n"` (two decimals).

## Requirements

- NVIDIA Jetson Orin Nano
- Intel RealSense D435i (USB)
- `pyrealsense2` (Intel RealSense SDK Python bindings)
- `pyserial`

```bash
pip install pyserial
```

`pyrealsense2` on Jetson (aarch64) is usually installed by building or installing librealsense following Intel's Jetson instructions; a plain `pip install` may not be available for your setup.

## Serial port

The script opens `/dev/ttyTHS1` at 115200 baud. Check which device nodes exist on your board:

```bash
ls /dev/ttyTHS*
```

Your user needs permission to open the port:

```bash
sudo usermod -aG dialout $USER   # then log out and back in
```

Confirm the physical UART pins for your carrier board in NVIDIA's pinout documentation before wiring. Jetson GPIO and the STM32 both use 3.3 V logic levels; cross TX/RX and share ground.

## Run

```bash
python3 imu_read.py
```

Press Ctrl+C to stop.

## Parameters in the script

| Name | Value | Meaning |
|---|---|---|
| Serial port / baud | `/dev/ttyTHS1`, 115200 | Link to the STM32 |
| Accel stream | 63 Hz | `rs.stream.accel` |
| Gyro stream | 200 Hz | `rs.stream.gyro` |
| `alpha` | 0.98 | Complementary-filter weight for the gyro-integrated estimate |

## Notes on the script

- Pitch is printed and sent only when both an accelerometer and a gyroscope sample are present in the frameset.
- The serial port and the RealSense pipeline are closed when you press Ctrl+C.
- See the "Known limitations" section of the top-level README for remaining issues.
