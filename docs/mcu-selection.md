# Controller (MCU) selection

The original controller board is dead (see the [design-notes decision log](design-notes.md#decision-log)).
Our own MCU drives the power board's **2×3 gate headers** directly. There's a
large catalogue of boards on hand, so the job is choosing, not sourcing.

## Requirements

| Requirement | Value | Source |
|---|---|---|
| Gate-driver input logic level | **3.3 V is fine**. IR2101 family: "3.3 V, 5 V and 15 V input logic compatible". IRS2101 V_IH ≥ 2.5 V, V_IL ≤ 0.8 V | Infineon IR2101S listing; IRS2101 datasheet (check against the IR2101S datasheet PD60043) |
| PWM outputs | 2 complementary pairs (one per leg), each fanned out to 3 drivers' HIN/LIN, so 4 pins driving 12 inputs | [design-notes](design-notes.md) (3 + 3 paralleled H-bridge) |
| Hardware dead-time | **Required.** The IR2101 has no internal dead-time (general knowledge; check the datasheet) | — |
| Fault / break input (hardware shutdown on overcurrent) | Strongly preferred | — |
| ADC channels | Current (×2 shunts), bus voltage, throttle, temperature | recon |
| PWM frequency | ~16–20 kHz | design-notes |
| Supply available | **12 V** on `J3D` (confirmed by the mating `J3DM` silkscreen). Current budget TBD | [recon](recon/README.md) |
| Outputs safe during reset/boot | **Required.** Gate pins must not glitch high while the MCU boots | SAFETY |

## Candidates (on hand)

| Board / MCU | Logic V | Complementary PWM + HW dead-time | Fault / break input | ADC | Notes | Verdict |
|---|---|---|---|---|---|---|
| **ESP32** (original/WROOM, or S3) | 3.3 V | **Yes**: MCPWM, 2 units × 3 operators, with a dead-time generator | **Yes**: MCPWM fault inputs and trip-zone | 12-bit, nonlinear (needs calibration) | First-class ESP-IDF motor-control API. Wi-Fi/BLE for telemetry. **ESP32-S2 and -C3 have no MCPWM.** Avoid strapping pins (0, 2, 5, 12, 15) and pins that toggle at boot for the gate signals | **Recommended** |
| **Teensy 3.x** (K20/K64/K66) | 3.3 V (3.2 is 5 V tolerant) | **Yes**: FlexTimer (FTM) combine/complementary mode with dead-time | **Yes**: FTM fault inputs | 16-bit (≈12–13 usable) | A classic motor-control timer, but Teensyduino doesn't expose dead-time or fault, so it needs register-level code | Good alternative |
| **Teensy 4.1** (i.MX RT1062) | 3.3 V, **not 5 V tolerant** | **Yes**: FlexPWM with dead-time | **Yes**: FlexPWM fault inputs (via XBAR) | 12-bit | Big overkill. The register-level setup is more involved than Teensy 3 | Works, overkill |
| ESP8266 | 3.3 V | **No**: software PWM only | No | 1 channel | Can't safely drive a bridge | Reject |
| Arduino Uno / Nano (ATmega328P) | 5 V | Partial: Timer1 inverted pair with offset compare emulates dead-time. Only 1 good 16-bit timer | No hardware break | 10-bit | Possible for one pair but fragile, with no hardware trip | Reject |

## Safety notes common to all candidates

- During reset and boot the MCU pins float or toggle. The power board must hold
  every HIN/LIN **low** on its own. Check whether its `103` resistor networks are
  pull-downs. If not, add 10 kΩ pull-downs at the 2×3 headers.
- Bring up the PWM with **no bus voltage** (12 V gate supply only) and check
  the dead-time on a scope before any bus power. See [SAFETY.md](SAFETY.md).
- Route a hardware overcurrent comparator to the fault input. Don't rely on
  firmware alone to trip.
