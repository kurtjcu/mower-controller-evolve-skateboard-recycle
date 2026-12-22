# 2026-12-20 — Top-side photo survey

## Question

What can we identify from a single overview photo of the board's top side,
before probing anything?

## Setup

- Board state: as removed from the skateboard. Motor-phase and battery leads still attached. Mounted on foam with brass standoffs.
- Power: none
- Load: none
- Instruments: phone camera; full-resolution crops for reading markings
- Safety check: not powered, nothing probed

## Expected result

We expect to identify the functional blocks (bus input, bulk caps, gate
drivers, logic supply, control connector) and read some part markings. We
don't expect to see the MOSFETs, which are believed to be on the heatsink side.

## Procedure and observations

Photo: [photos/2026-12-20_top_overview.jpg](../photos/2026-12-20_top_overview.jpg)

1. **Silkscreen** reads *"Dual Motor Driver Board For Evolve Skateboards — By A.M. 20160404"*, with an "evolve" logo. Part of it is under white silicone. So this is a dual-motor board dated 2016-04-04 (if that's a date code).
2. **Two motors × three phases.** The left edge has phase pads **U, V, W** (yellow/green/blue wires). The right edge has **A, B, C** (also yellow/green/blue). That's 6 half-bridge outputs in total.
3. **Designator suffixes** follow the phase, e.g. `D1A`, `U1A`, `R7A`, `C3U`, `D2V`. Parts with a **D** suffix (`C3D`, `C4D`, `J3D`, `U1D`, `R2D`) seem to be the shared/DC section.
4. **Battery input**: red and black leads, top right.
5. **Bulk capacitors**:
   - top: 2× **Nichicon 470 µF 63 V** electrolytics (C3D/C4D area)
   - bottom: 2× electrolytics (C5D/C6D area). Brand not legible, printed "85 °C" and lot codes `B1218` / `B1330`. Value and voltage are on the hidden side.
6. **Per-phase driver cell** (repeated 6×):
   - an SOIC-8 chip, marking read as **IR2101S** (partly legible; same on the U and A cells)
   - an SMA diode marked **RS1M** next to it (`D1x`)
   - a pair of 1206 ceramics, and small resistors (`R7x`, `R3x`…)
   - a second SMA-package part, `D2x`, beside each phase pad. Marking not read.
7. **Wire loops**: two bent thick-wire loops are soldered across pads at the top, one labelled **R2D** (top left) and another at top right. The "R" designator suggests **wire current shunts** (unconfirmed).
8. **Centre power supply**:
   - `U1D`: a 5-lead TO-263 (D2PAK-5) regulator, top marking not visible
   - a shielded SMD power inductor marked **680**, glued down with white silicone
   - `C100`: a tantalum marked **157C / 30161**

   Together these look like a buck converter running off the bus.
9. **Headers, all female**:
   - `J3D`: 2×4, top centre
   - two 2×4 headers in the middle, with small resistor networks marked `103` between them
   - two 2×3 headers in the bottom corners
10. **No microcontroller on this side.** There are no QFP/QFN parts or crystal, and no radio.
11. Kurt confirmed the **power MOSFETs are on the back, mounted to the heatsink**. Part numbers aren't known yet.
12. Kurt confirmed the **three 2×4 headers** (`J3D` and the two centre ones) took the **original controller board**, which handled the **motor hall sensors** and other I/O.
13. Kurt's view: this board is **"dumb"**. It only carries gate-drive silicon for the MOSFETs on the other side, plus current measurement. Hall sensors did not pass through it. The two **2×3 headers**, one per motor side (bottom left by U/V/W, bottom right by A/B/C), are therefore more likely **current-sense outputs** than hall pass-throughs (unconfirmed; needs a meter trace to the shunts).

## Result

- This is a **power board only**. Control almost certainly came from a separate logic board that plugged into the female headers. That's the best case for us: the gate-driver inputs should come out on those headers, so our own MCU could plug in where the original logic board went.
- **Gate drivers: IR2101S (likely).** From memory of the datasheet, to be checked:
  - VCC is 10–20 V
  - the high-side and low-side inputs (HIN/LIN) are independent and non-inverting
  - there is **no built-in dead-time or shoot-through protection**, so our MCU must generate the dead-time
  - the logic-high threshold is about 3 V, so 3.3 V logic may be marginal
- **The buck converter probably makes ~12 V for the gate drivers, not 5 V.** IR2101 VCC must be ≥10 V, and `157C` reads as 150 µF / 16 V in AVX tantalum coding, a voltage rating that suits a ~12 V rail. The 68 µH (`680`) inductor is typical of a LM2596/LM2576-class buck in a TO-263-5 package. The 5 V/3.3 V logic rail was probably on the missing logic board.
- **63 V bulk caps** suggest a pack of 50 V or less (e.g. 10S ≈ 42 V or 12S ≈ 50 V). That's an inference from the cap rating, not a measurement.

### Correction (later the same day)

The 2×3 headers are **not** current-sense outputs. The
[controller board survey](2026-12-20-controller-board-survey.md) shows its
mating 2×3 headers labelled **U V W** and **C B A**, so they carry the
**gate-drive signals**. Also, `J3DM` on the controller is silkscreened **+12V / GND**,
which confirms the buck output is 12 V.

**Second correction:** a later trace put the gate drive on **J1D/J2D**. The
2×3s are probably phase-voltage sense. See
[gate socket notebook](2026-12-20-gate-socket-ground-pins.md).

## Follow-ups

- [ ] Photograph the **bottom/heatsink side**, then read the MOSFET markings (count per phase, part number).
- [ ] Macro photos: U1D marking, a `D2x` diode marking, the top-right loop's designator, the bottom caps' value/voltage side.
- [ ] Unpowered: map every header pin to driver HIN/LIN pins, VCC, GND and shunts → [nets-and-testpoints.md](../docs/recon/nets-and-testpoints.md)
- [ ] Get the IR2101S datasheet. Confirm VCC range, input thresholds, no dead-time, and the pinout.
- [ ] Find out whether the original logic board / remote receiver still exists.
- [ ] First powered test (later): current-limited bench supply on the bus. Measure the U1D output at C100.
