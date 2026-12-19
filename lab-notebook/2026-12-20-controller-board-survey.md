# 2026-12-20 — Controller board survey (connector side)

## Question

What is on the original controller board? And which of its connectors carry
the gate-drive signals to the power board?

## Setup

- Board state: controller board separated from the power board. Connector side up. Has magnet-wire rework (see below).
- Power: none
- Instruments: phone camera; full-resolution crops for reading markings
- Safety check: not powered

## Expected result

We expect an MCU, the hall sensor inputs, and the logic regulators. Kurt
expects the phase drive to be on the "end" connectors.

## Procedure and observations

Photo: [photos/2026-12-20_controller_connector-side.jpg](../photos/2026-12-20_controller_connector-side.jpg)

1. **Silkscreen**: *"Dual Motor Controller For Evolve Skateboards — By A.M. 20160304"*. The same designer as the power board ("A.M."), dated a month earlier (power board: 20160404).
2. **Designators end in `DM`**, mirroring the power board's `D` suffix: `J1DM`, `J2DM`, `J3DM`, `J5DM`. These are the mating halves of the power board's `J?D` female headers.
3. **Gate-drive connectors: the two 2×3 male headers in the top corners.**
   - `J5DM`, top left, has silkscreen **U V W** under its three columns
   - the top-right header has silkscreen **C B A**
   - 2 rows × 3 phases = 6 pins, which fits **HIN + LIN for each phase of one motor**
   - each has a bank of resistors (`R46`–`R60`, `R3`–`R12`, `R52`–`R57`) between it and the MCU: series and/or pull-down resistors on the gate lines (unconfirmed)
   - this matches Kurt's view that phase drive is on the end connectors, and **corrects** the earlier guess that the power board's 2×3 headers were current-sense outputs
4. **`J3DM` (2×4, bottom centre)**: silkscreen **+12V** and **GND** beside its pins. So the power board's buck supplies **12 V** to the controller. This confirms the earlier inference that the buck makes ~12 V for the IR2101s, not 5 V.
5. **`J1DM` (2×4, centre right)**: no pin labels visible. It sits near `U3` (the LM358), so probably current-sense / shunt signals (unconfirmed).
6. **`J2DM` (2×4 footprint, centre left)**: **header removed.** Several pads, and the two locating holes, have **fine magnet wires** running to the MCU and to the radio module. That's rework, either factory or a previous owner. Its original purpose is unknown.
7. **MCU `U1`**: an LQFP-48 with an **ST logo**. The part number is hidden under the magnet wires, so it's probably an STM32 (unconfirmed). Crystal `Y1` is next to it.
8. **`SWD` header**: a 3-pin through-hole header at the right edge, labelled `SWD`, with a square pin-1 pad. Probably SWDIO/SWCLK/GND.
9. **Logic supply chain**:
   - `U5`: a DPAK regulator with an ST logo, likely 12 V → 5 V (unconfirmed)
   - `C24`: a 150 µF tantalum marked `157C`
   - `U6`: **AMS1117** in SOT-223, likely 5 V → 3.3 V (unconfirmed)
10. **Current sensing**:
    - `U3` = **LM358** (TI), a dual op-amp, probably shunt amplifiers
    - `U4` = SOIC-14, marking not legible (a quad comparator/op-amp?)
    - `U9` = SOIC-8 next to a 2-pad **`PSEN`** connection, with trimpot `R15`. Power/pack sense? (unconfirmed)
11. **`U2`**: Atmel, marked `ATMLH6?? 16CM`. An AT24C16-class I²C EEPROM, likely for settings.
12. **Left edge: three 5-pin white connectors (≈2.5 mm pitch).**
    - The middle and bottom ones each have a `101` resistor network (100 Ω, series) and a `103` network (10 kΩ, pull-ups). That's the classic **hall sensor input** pattern: 5 V, GND, H1–H3. One per motor.
    - The top one is near `D2` (`M7` = 1N4007-class), `U10` (SOT-23) and `L6`. Its purpose is unknown, possibly power/switch/lights.
13. **Right edge**:
    - `RLYCON`, a 3-pin connector
    - an `RL1` footprint
    - `UART`, a 4-pin connector
    - transistors `Q2` and `Q3`
    - `DAC`, a 3-pin header at top right
14. **Radio module** at bottom right: a black daughterboard silkscreened **`YJ-1303S`** (approximate reading), partly under white silicone. It's the remote receiver, with one magnet wire running to it.

## Result

- **Phase drive = the 2×3 headers.** On the power board these are the two 2×3 female headers in the bottom corners, one per motor (U/V/W and A/B/C). Each likely carries the 6 gate inputs for one motor: 3× HIN + 3× LIN.
- **12 V confirmed** by the silkscreen on `J3DM`.
- **Two ways to control the board are now open:**
  1. **Keep the controller board and write our own firmware** for its ST MCU over the 3-pin SWD header. Halls, UART, radio, current-sense amps, EEPROM and the regulators are all already there.
  2. **Plug our own MCU** into the power board's 2×3 (gate) and 2×4 (12 V, sense) headers instead. This needs only the pin map.
- The `J2DM` rework is a caution flag for option 1. This board has been modified, and we don't know why.

### Update (later the same day): connector roles revised

Tracing the power board showed the **gate drive is on J1D/J2D** (2 signals per
phase), not on the 2×3s. The 2×3s are probably phase-voltage sense. See
[gate socket notebook](2026-12-20-gate-socket-ground-pins.md).

### Update (later the same day): controller dead

Kurt reports the controller board is **dead**. Option 1 (reflash it) is
dropped, and so are the follow-ups about its MCU part number and the `J2DM`
rework. The board is kept as a wiring reference only. See the decision log in
[design-notes.md](../docs/design-notes.md).

## Follow-ups

- [ ] Photograph the controller board's **other side**, where the MCU's top marking may be clear of wires.
- [ ] Read the MCU part number (lift the magnet wires gently or use angled light).
- [ ] Unpowered meter map: on each 2×3, which pin goes to which IR2101 HIN/LIN on the power board.
- [ ] Unpowered meter map of `J1DM`, `J3DM` and the `J2DM` pads.
- [ ] Ask what the `J2DM` magnet-wire rework was for (factory fix? previous owner?).
- [ ] Before any SWD work: decide whether erasing the original firmware is OK. It can't be restored, and its contents won't be published here.
