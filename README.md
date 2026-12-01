# RealSense IMU-Based Stepper Motor Control using STM32

An Intel RealSense D435i on an NVIDIA Jetson Orin Nano measures pitch from its IMU and streams it over UART to an STM32 Nucleo-G474RE. The STM32 drives a 28BYJ-48 stepper motor (through a ULN2003 driver) in the direction that corresponds to the sign of the pitch, and stops stepping when the pitch is inside a small dead band.

![Wiring diagram](docs/wiring-diagram.svg)

## How it works

```
RealSense D435i (IMU)
        │ USB
        ▼
Jetson Orin Nano  ── imu_read.py: accel + gyro → complementary filter → pitch (deg)
        │ UART, 115200 8N1, one "<pitch>\n" text line per sample
        ▼
STM32 Nucleo-G474RE (USART1) ── parses pitch, decides direction
        │ 4 GPIO outputs
        ▼
ULN2003 driver ──► 28BYJ-48 stepper motor
```

1. **Pitch estimation (Jetson).** `jetson/imu_read.py` reads the D435i accelerometer (63 Hz) and gyroscope (200 Hz), computes pitch from the accelerometer, and fuses it with the gyro rate using a complementary filter (`alpha = 0.98`).
2. **Transmission.** Each pitch value is sent as ASCII text with two decimals and a newline, for example `-4.37\n`.
3. **Reception (STM32).** The firmware reads USART1 byte by byte, assembles a line, and converts it with `atof()`.
4. **Control.**

   | Pitch | Motor |
   |---|---|
   | below −3.0° | steps in one direction |
   | above +3.0° | steps in the opposite direction |
   | −3.0° to +3.0° | stops stepping |

   Stepping uses an 8-state half-step sequence with a nominal 3 ms between step updates. Which physical direction (clockwise or counter-clockwise) corresponds to which sign depends on your coil wiring and mounting.

## Hardware

| Part | Notes |
|---|---|
| NVIDIA Jetson Orin Nano | Runs the Python script |
| Intel RealSense D435i | Provides accelerometer and gyroscope data over USB |
| STM32 Nucleo-G474RE | Runs the firmware |
| ULN2003 driver board | Drives the stepper coils |
| 28BYJ-48 stepper motor | 5 V unipolar stepper |
| External 5 V supply | Powers the motor/driver. Do not power the motor from MCU GPIO |
| Jumper wires | UART (3 wires), motor inputs (4 wires), grounds |

## Wiring

**UART (Jetson ↔ STM32)**

| Jetson | STM32 |
|---|---|
| UART TX | PC5 (USART1_RX) |
| UART RX | PC4 (USART1_TX) |
| GND | GND |

UART settings: USART1, 115200 baud, 8 data bits, no parity, 1 stop bit.

**Stepper driver (STM32 → ULN2003)**

| STM32 pin | ULN2003 input |
|---|---|
| PA0 | IN1 |
| PA1 | IN2 |
| PA4 | IN3 |
| PB0 | IN4 |

Connect the ULN2003 power input to the external 5 V supply and join all grounds (Jetson, STM32, ULN2003, supply). More detail is in [docs/wiring.md](docs/wiring.md).

## Repository layout

```
.
├── jetson/
│   ├── imu_read.py          # RealSense IMU → pitch → UART
│   ├── requirements.txt
│   └── README.md
├── stm32/
│   ├── Core/                # Inc, Src, Startup (CubeIDE-generated + application source)
│   ├── imu_stepper.ioc      # CubeMX configuration
│   ├── .project .cproject .mxproject, *.ld   # CubeIDE project + linker scripts
│   └── README.md            # what is included / still missing
├── docs/
│   ├── wiring.md
│   └── wiring-diagram.svg
├── third_party_licenses/    # license texts supplied with ST/CMSIS drivers
├── LICENSE
└── README.md
```

## Setup

### Jetson
See [jetson/README.md](jetson/README.md). In short: install `pyrealsense2` and `pyserial`, enable and identify the UART device (the script uses `/dev/ttyTHS1`), then run:

```bash
python3 jetson/imu_read.py
```

### STM32
See [stm32/README.md](stm32/README.md). The repository contains the CubeMX `.ioc`, CubeIDE project files, linker scripts, startup file and `Core` sources. The `Drivers/` folder (HAL/CMSIS) is not stored here; CubeMX regenerates it from the `.ioc`. See that file for the exact steps.

## Project status

- [ ] Python script run on Jetson with D435i
- [ ] Firmware built and flashed to Nucleo-G474RE
- [ ] End-to-end test with motor connected
- [ ] Failsafe / timeout added

*Tick these boxes only for what you have personally verified on hardware. The repository preparation did not build or run any code.*

## Known limitations

- **No communication-loss failsafe.** If the Jetson stops sending, the last received direction stays active.
- **Coils stay energised when stopped.** When the pitch enters the dead band the firmware stops stepping but does not switch the four outputs off, so the last coil pattern keeps drawing current and the motor/driver can warm up.
- **Polling UART receive.** The main loop uses `HAL_UART_Receive` with a 1 ms timeout and no overrun handling. Behaviour at the Jetson's send rate has not been characterised.
- **Jetson script.** The `roll` value is calculated but unused, the serial port (`/dev/ttyTHS1`) is hard-coded, and pitch is sent once per IMU frameset with no rate limit. A mock test (no hardware) showed the script no longer crashes if a frameset lacks the accelerometer or gyroscope sample; it was not run against a real RealSense or Jetson.
- **CubeMX regeneration.** The application code in `main.c` now sits inside the standard `USER CODE` sections, so regenerating from the `.ioc` should keep it. This has not been tried; keep a copy of `main.c` the first time you regenerate.
- **Leftover pin config.** The `.ioc` assigns PA2/PA3 as USART2 pins (Nucleo default) without enabling USART2, so `MX_GPIO_Init()` sets those pins to the USART2 alternate function but no USART2 code runs. Harmless as far as I can tell, but untested.

## Safety

Educational prototype. Test with the motor unloaded first, and do not leave it running unattended until a UART timeout/failsafe is in place.

## License

Released under the MIT License (see [LICENSE](LICENSE)). Files generated by STM32CubeIDE/CubeMX and the ST HAL/CMSIS code carry their own STMicroelectronics license notices, which remain in effect for those files.
