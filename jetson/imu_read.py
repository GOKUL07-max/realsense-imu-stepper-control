
import pyrealsense2 as rs
import time
import math
import serial

ser = serial.Serial("/dev/ttyTHS1", 115200, timeout=1)

# Complementary filter variables
filtered_pitch = None
last_time = time.monotonic()
alpha = 0.98

# Create RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()

# Enable accelerometer
config.enable_stream(
    rs.stream.accel,
    rs.format.motion_xyz32f,
    63
)

# Enable gyroscope
config.enable_stream(
    rs.stream.gyro,
    rs.format.motion_xyz32f,
    200
)

# Start camera
pipeline.start(config)

print("Reading IMU data... Press Ctrl+C to stop.")

try:
    while True:

        # Wait for IMU frames
        frames = pipeline.wait_for_frames()

        # Get accelerometer frame
        accel_frame = frames.first_or_default(
            rs.stream.accel
        )

        # Get gyroscope frame
        gyro_frame = frames.first_or_default(
            rs.stream.gyro
        )

        if accel_frame and gyro_frame:

            # Convert frames to motion frames
            accel = accel_frame.as_motion_frame()
            gyro = gyro_frame.as_motion_frame()

            # Read IMU measurements
            accel_data = accel.get_motion_data()
            gyro_data = gyro.get_motion_data()

            # Calculate pitch from accelerometer
            accel_pitch = math.degrees(
                math.atan2(
                    -accel_data.x,
                    math.sqrt(
                        accel_data.y**2
                        + accel_data.z**2
                    )
                )
            )

            # Calculate roll from accelerometer
            roll = math.degrees(
                math.atan2(
                    accel_data.y,
                    accel_data.z
                )
            )

            # Calculate time interval
            now = time.monotonic()
            dt = now - last_time
            last_time = now

            # Convert gyro pitch rate to degrees/sec
            gyro_pitch_rate = math.degrees(
                gyro_data.x
            )

            # Complementary filter
            if filtered_pitch is None:

                # Initialize filter
                filtered_pitch = accel_pitch

            else:

                # Predict pitch using gyroscope
                gyro_pitch = (
                    filtered_pitch
                    + gyro_pitch_rate * dt
                )

                # Combine gyro and accelerometer
                filtered_pitch = (
                    alpha * gyro_pitch
                    + (1 - alpha) * accel_pitch
                )
                
                
            pitch_deg = filtered_pitch

            # Display pitch
            print(f"Pitch: {pitch_deg:.2f} degrees")

            # Send pitch to STM32
            ser.write(f"{pitch_deg:.2f}\n".encode())

except KeyboardInterrupt:
    print("\nStopping IMU...")

finally:
    pipeline.stop()
    ser.close()
    print("RealSense stopped.")

