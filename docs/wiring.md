# Wiring

![Wiring diagram](wiring-diagram.svg)

## UART: Jetson ↔ STM32 (USART1, 115200 8N1)

| Jetson | STM32 Nucleo-G474RE |
|---|---|
| UART TX | PC5 (USART1_RX) |
| UART RX | PC4 (USART1_TX) |
| GND | GND |

TX goes to RX and RX goes to TX. Both sides use 3.3 V logic. The script opens `/dev/ttyTHS1`; confirm which header pins that device uses on your Jetson carrier board.

## Motor driver: STM32 → ULN2003

| STM32 pin | ULN2003 input |
|---|---|
| PA0 | IN1 |
| PA1 | IN2 |
| PA4 | IN3 |
| PB0 | IN4 |

PA0, PA1, PA4 and PB0 are also available on the Nucleo Arduino-style header (A0 to A3 on the standard Nucleo-64 layout). Check ST's Nucleo-64 user manual for your board revision. PC4 and PC5 are on the ST morpho connector.

## Power

- Power the ULN2003 board and the 28BYJ-48 from an external 5 V supply.
- Connect the supply's ground to the STM32 ground and the Jetson ground (common ground).
- Do not power the motor from an STM32 GPIO pin or from the Jetson header.
- Plug the 28BYJ-48 into the 5-pin connector on the ULN2003 board.

## Pre-power checklist

- [ ] TX/RX crossed between Jetson and STM32
- [ ] All grounds joined
- [ ] ULN2003 powered from the external supply only
- [ ] IN1 to IN4 match PA0, PA1, PA4, PB0 in order
