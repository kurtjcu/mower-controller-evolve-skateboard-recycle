# Controller (MCU) selection

There is a large catalogue of MCUs and dev boards on hand, so the job is
**choosing**, not sourcing. Choose after recon answers the gate-driver
questions. Until then, this page collects the requirements.

## Requirements (fill in from recon)

| Requirement | Value | Source |
|---|---|---|
| Gate-driver input logic level | TBD (3.3 V / 5 V) | gate-driver datasheet |
| Number of PWM outputs needed | TBD (2 complementary pairs for an H-bridge, or 4 independent) | design-notes |
| Hardware dead-time insertion needed? | TBD (only if the driver lacks it) | gate-driver datasheet |
| Fault input / break input (shutdown on overcurrent) | Strongly preferred | — |
| ADC channels (current, bus voltage, throttle, temperature) | TBD | recon |
| PWM frequency | ~16–25 kHz (above audible) | — |
| Supply available on the board | TBD (rail, current budget) | recon |
| Comms to the board (SPI config?) | TBD | gate-driver datasheet |

## Desirable

- Motor-control timers with complementary outputs + dead-time + break input
  (e.g. advanced-control timers on STM32, MCPWM on ESP32)
- A familiar toolchain that builds inside a distrobox
- A watchdog that keeps the outputs **off** on reset

## Candidates

| Board / MCU | Logic V | Complementary PWM + dead-time | Break / fault input | ADC | Notes | Verdict |
|---|---|---|---|---|---|---|
| | | | | | | |
