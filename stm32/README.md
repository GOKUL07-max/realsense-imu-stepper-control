# STM32 firmware (Nucleo-G474RE)

Receives pitch values from the Jetson over USART1 and drives a 28BYJ-48 stepper through a ULN2003 board.

## What is in this folder

```
imu_stepper.ioc                      # STM32CubeMX configuration (NUCLEO-G474RE)
.project, .cproject, .mxproject      # STM32CubeIDE project (project name: imu_stepper)
STM32G474RETX_FLASH.ld               # linker script (run from flash)
STM32G474RETX_RAM.ld                 # linker script (run from RAM)
Core/
├── Inc/      main.h, stm32g4xx_hal_conf.h, stm32g4xx_it.h
├── Src/      main.c, stm32g4xx_hal_msp.c, stm32g4xx_it.c,
│             system_stm32g4xx.c, syscalls.c, sysmem.c
└── Startup/  startup_stm32g474retx.s
```

These are the STM32CubeIDE/CubeMX-generated files plus the application logic in `main.c`.

## Not included yet

The `Drivers/` folder (`STM32G4xx_HAL_Driver` and `CMSIS`) is not stored in this repository. The `.cproject` expects:

- `Drivers/STM32G4xx_HAL_Driver/Inc` and `.../Inc/Legacy`
- `Drivers/CMSIS/Device/ST/STM32G4xx/Include`
- `Drivers/CMSIS/Include`

CubeMX recreates these from the `.ioc` (it is configured for `STM32Cube FW_G4 V1.6.3`), so you do not need to commit them.

## Opening the project in STM32CubeIDE

1. **File → Import → General → Existing Projects into Workspace**, then select this `stm32/` folder.
2. Open `imu_stepper.ioc` and run **Project → Generate Code**. CubeMX may need internet access to download the firmware package, which fills in `Drivers/`.
3. Build and flash to the Nucleo-G474RE.

`main.c` keeps the application code inside the standard `USER CODE` sections, so code generation should preserve it. Keep a copy of `main.c` the first time you generate, and compare afterwards.

*These steps describe the intended workflow. They have not been run during repository preparation.*

## Configuration used by the code

These values are in the `.ioc` and match what `main.c` and the MSP file set up:

| Item | Setting |
|---|---|
| Clock | HSI (16 MHz) → PLL (M = 4, N = 85, R = 2) → 170 MHz SYSCLK, AHB/APB1/APB2 dividers = 1, voltage scale 1 boost, flash latency 4 |
| USART1 | 115200 baud, 8 data bits, no parity, 1 stop bit, TX+RX, no flow control, 16x oversampling, FIFO mode disabled, clock source PCLK2 |
| USART1 pins | PC4 = TX, PC5 = RX (alternate function AF7) |
| Motor outputs | PA0, PA1, PA4, PB0: push-pull output, no pull, low speed, initial level low |

The `.ioc` also assigns PA2/PA3 as USART2_TX/RX (the Nucleo board default), but the USART2 peripheral itself is not enabled, so the only trace is the pin alternate-function setup in `MX_GPIO_Init()`; there is no USART2 initialisation.

## Behaviour

- Pitch < −3.0° → step in one direction; pitch > +3.0° → opposite direction; otherwise no stepping.
- Half-step sequence of 8 states, minimum 3 ms between step updates (`HAL_GetTick()`).
- Input: ASCII line ending in `\n` (a `\r` is ignored), at most 31 characters, parsed with `atof()`.

See the top-level README for known limitations (no communication timeout, coils not released when stopped).

## Build status

The sources were inspected but **not compiled or flashed** during repository preparation.
