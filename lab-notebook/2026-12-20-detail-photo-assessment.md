# 2026-12-20 — Detail photo assessment (7 close-ups, power board top)

## Question

Can close-up photos resolve the open part identities: gate driver, DC-DC
regulator, inductor, D2x, resistor values, and the J1D/J2D wiring?

## Setup

- Board state: power board, top side. Controller removed.
- Power: none
- Method: 7 close-up photos, each assessed independently by a separate reviewer
  working from full-resolution crops, then collated here. Key readings
  (driver, U1D, inductor) were re-checked directly on the crops.

| Photo | Shows |
|---|---|
| [J1D-J2D headers](../photos/2026-12-20_top_J1D-J2D-headers.jpg) | centre: J1D/J2D, RN1–RN4, C100, B/C drivers (rotated 90°) |
| [phase B-C corner](../photos/2026-12-20_top_phase-B-C-corner.jpg) | bottom-right: phase C cell, phase B pad, J1D edge, 2×3 `J4D` |
| [centre, U1D, phase V](../photos/2026-12-20_top_centre-U1D-phase-V.jpg) | U1D, inductor, V driver, headers |
| [phase U, J3D](../photos/2026-12-20_top_phase-U-J3D.jpg) | U cell, J3D, U1D, Nichicon caps |
| [centre, phases V-W](../photos/2026-12-20_top_centre-phase-V-W.jpg) | V/W cells, headers |
| [phase U, U1D](../photos/2026-12-20_top_phase-U-U1D.jpg) | U cell, U1D (landscape) |
| [phases A-B, headers](../photos/2026-12-20_top_phase-A-B-headers.jpg) | A/B cells, J1D/J2D/J3D |

## Expected result

Better reads of the markings. No MOSFET info, since none of the photos show the underside.

## Observations (collated)

| Part | Reading | Agreement | Confidence |
|---|---|---|---|
| Gate drivers | **`IR2101S` / `634P` / IR logo / `H 7N7A`** (date code 634P) | 5 of 7 photos read `IR2101S` clearly. The others were illegible, and none contradicted it | **high** |
| U1D | **National Semiconductor `LM2596HVS -12`**, lot `YTM41RRP` | 3 photos; checked on a crop | **high** |
| Buck inductor | **`330` = 33 µH**. The earlier `680` reading was this marking upside down | 4 photos; checked on a crop | **high** |
| C100 | `▲157C` / `30161`: tantalum, 150 µF, voltage code not decoded | all | med |
| D1x | `RS1M` | all | high |
| D2x (beside each phase pad) | `YV` + a small logo, SMA. Part not identified | 3 photos | low |
| R3x, R7x | `1000` = 100 Ω (likely gate resistors) | 4 photos | med |
| R4x, R5x, R6x, R8x, R9x, R10x | `473` = 47 kΩ (one photo read `472`) | 4 of 5 photos | med–high |
| R11x (beside phase pad / D2x) | `1003` = 100 kΩ (other readings: `103`, `0R03`) | 3 of 5 photos | med |
| RN1–RN4 | `103` = 4 × 10 kΩ arrays, 2×2 block between J1D and J2D | all | high |
| 2×3 bottom right | silkscreen **`J4D`** | 1 photo | med |

Other observations:

- **J1D and J2D are SMD headers, with solder tails on one side only.** No pad numbers
  are silkscreened. Trace routing between the headers and the drivers couldn't be followed pin by pin.
- Traces from J1D's tails run toward the A/B/C side, which supports **J1D = A/B/C, J2D = U/V/W**.
- **J2D shows heavy solder and flux residue on its tails.** That matches the removed and
  rewired `J2DM` on the dead controller. Something was reworked on this connection.
- **Green corrosion on U1D's middle lead** (pin 3 = GND on an LM2596). Inspect and clean it
  before power-up.
- The bottom bulk caps' value and voltage still aren't visible (lot codes `B1218`/`B1330`, 85 °C).
- The R2D wire loop is consistent with a shunt. No value can be read.

## Result

- **Gate driver = IR2101S (confirmed).** HIN + LIN per phase, no internal dead-time.
  Inputs low means that half-bridge is off.
- **DC-DC = LM2596HVS-12.** Fixed 12 V out, **60 V max input**. Its dropout means
  the bus must be roughly ≥ 14–15 V before the 12 V rail regulates (check the datasheet).
  The 60 V rating and the 63 V caps fit a ≤ 12S pack.
- **Inductor is 33 µH**, which corrects the earlier `680` reading.
- R11x (100 kΩ) beside each phase pad, with the D2x diode, may be the top of the
  phase-voltage feedback divider that goes to the 2×3 sockets (inference).

## Follow-ups

- [ ] **Underside photo**: MOSFET part numbers and count (still unknown).
- [ ] Inspect and clean the corrosion on U1D pin 3 before any power.
- [ ] Meter check sheet in [nets-and-testpoints.md](../docs/recon/nets-and-testpoints.md) (J1D/J2D pin map, pull-downs).
- [ ] Check the J2D solder joints under magnification (rework residue).
- [ ] LM2596HVS datasheet: minimum input for a 12 V output.
