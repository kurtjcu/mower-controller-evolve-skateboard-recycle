# Controller (MCU) selection

The original controller board is dead (see the [design-notes decision log](design-notes.md#decision-log)).
Our own MCU drives the power board's gate-drive sockets **J1D and J2D** directly. There's a
large catalogue of boards on hand, so the job is choosing, not sourcing.

## Requirements

| Requirement | Value | Source |
|---|---|---|
| Gate-driver input logic level | **IR2101(S): V_IH ≥ 3.0 V, V_IL ≤ 0.8 V** (VCC 10–20 V). I_IN+ ≤ 10 µA at 5 V. Abs max V_IN = −0.3 V … VCC + 0.3 V. **Internal pull-downs** on HIN/LIN. 3.3 V logic clears V_IH by only 0.3 V, so **with a 3.3 V MCU, buffer through a 5 V-powered 74AHCT125/74HCT245** (V_IH ≈ 2 V, outputs 5 V). A 5 V MCU can drive the inputs directly | IR PD60043 Rev. O, static characteristics table and block diagram |
| PWM outputs | **2 complementary pairs** (one per leg), each fanned out to 3 drivers' HIN/LIN on J1D/J2D, so 4 pins driving 12 inputs | [notebook](../lab-notebook/2026-12-20-gate-socket-ground-pins.md), [design-notes](design-notes.md) |
| Hardware dead-time | **Required.** The IR2101 has none (general knowledge; check the datasheet) | — |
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
| **Arduino Nano** (ATmega328P) | **5 V, so no buffer needed** | Timer1 in phase-correct mode, one output inverted, with the compare values offset. The timer hardware generates the dead time on every edge. Only 1 good 16-bit timer, so only 1 pair | No hardware break | 10-bit | The MVP (option B) needs only **one** pair (all 6 HIN on pin 9, all 6 LIN on pin 10), at fixed duty | **Chosen for the MVP** (was "Reject" before the MVP was reduced to one pair) |

## Decision (2026-12-20): Arduino Nano for the MVP

The MVP is single-ended with **high-side drive** (option B: motor + to the phases,
motor − to battery −, HIN = drive). There is no enable input: it soft-starts at power-up.
All 6 half-bridges run in parallel at a fixed duty (80% on the bench firmware)
(see [design-notes](design-notes.md)). That needs one complementary pair, and
the Nano covers it.

| Nano pin | Goes to | Notes |
|---|---|---|
| **D11 (OC2A)** | all HIN: J1D-1, 5, 7 and J2D-2, 6, 8 | Timer2, non-inverting. 220 Ω in series recommended |
| **D3 (OC2B)** | all LIN: J1D-2, 6, 8 and J2D-1, 5, 7 | Timer2, inverting. 220 Ω in series recommended |
| GND | **J3D-5…8**. Also J1D-4 / J2D-3 as a ground run alongside the signal wires | **Never J1D-3 or J2D-4: those are the shunt sense** |

(J1D/J2D pin numbers are silkscreen-based, corrected 2026-12-20. See [nets-and-testpoints](recon/nets-and-testpoints.md).)

**Pins moved from D9/D10 to D11/D3 (2026-12-22).** A solder bridge between D9 and D10
damaged D9 on the bench Nano ([notebook](../lab-notebook/2026-12-22-hin-lin-in-phase-solder-bridge.md)).
Timer2 drives D11/D3 at a fixed 31.4 kHz (Kurt's choice over 3.9 kHz). A fresh Nano can go back
to Timer1 on D9/D10 at 20 kHz by building with `-DGATE_TIMER2=0`.
| VIN | J3D-3 or 4 (12 V) | See the note on 12 V into VIN below |

**12 V into VIN.** This is fine for the bench, but use a dedicated 5 V supply for the mower.
- The official Nano spec recommends 7–12 V on VIN, with absolute limits of 6–20 V.
- Clones usually carry an AMS1117-5.0 regulator, rated 15 V maximum.
- 12 V is at the top of the recommended range. At about 20 mA, the regulator dissipates about 0.15 W.
- Forum reports of clones blowing at 12 V involve heavier loads or supply spikes.
- For the mower, where the rail will carry motor noise, feed a separate 5 V buck module
  (or a 7805) from the 12 V rail into the Nano's **5V** pin, and leave VIN unconnected.

- **PWM:** 31.4 kHz on Timer2 (TOP = 255, phase correct), or 20 kHz on Timer1
  (TOP = 400). Either way **2 µs dead time** (32 counts of 62.5 ns).
  - At 31.4 kHz the dead time is 12.5% of each period, and switching loss is
    roughly 1.5× that at 20 kHz (estimate; the gates are slow).
  - This is conservative on purpose. The IR2101 itself needs only about
    150–220 ns per switch, with a 50 ns mismatch between outputs (PD60043).
  - The real limit is the MOSFET turn-off time. Those MOSFETs are unidentified.
  - If R3x/R7x (100 Ω) are the gate resistors, a gate of about 10 nF takes about
    1.4 µs to fall below threshold. That is **(unconfirmed)**.
  - Measure the LO/HO fall time on a scope before reducing the dead time.
- **Low-side minimum:** the low side stays on for at least 5% of each period, to
  keep the bootstrap caps charged.
- **Firmware:** [firmware/nano-mvp](../firmware/nano-mvp/). Build with
  `bash scripts/pio run`, upload with `bash scripts/pio run -t upload`.
  PlatformIO runs through `uvx` in the `dev` distrobox.
- **USB ground:** a USB-connected laptop shares ground with the power stage. Use
  it on the bench supply only. Disconnect it, or run the laptop on battery, once
  a motor is connected.

If we later add current limiting, voltage compensation or a hardware trip,
move up to the ESP32 or Teensy 3.x (see the table above).

## Safety notes common to all candidates

- During reset and boot the MCU pins float or toggle. The power board must hold
  every HIN/LIN **low** on its own. Check whether its `103` resistor networks are
  pull-downs. If not, add 10 kΩ pull-downs at J1D/J2D.
- Bring up the PWM with **no bus voltage** (12 V gate supply only) and check
  the dead-time on a scope before any bus power. See [SAFETY.md](SAFETY.md).
- Route a hardware overcurrent comparator to the fault input. Don't rely on
  firmware alone to trip.
