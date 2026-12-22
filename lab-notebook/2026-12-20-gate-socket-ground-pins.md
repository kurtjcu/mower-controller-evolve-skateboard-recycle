# 2026-12-20 — Gate socket ground pins

## Question

Which pins on the power board's two 2×3 gate sockets are ground?

## Setup

- Board state: power board only, with the controller board removed
- Power: none
- Instruments: multimeter, continuity mode
- Safety check: unpowered

## Expected result

If the drivers were IR2101 (separate HIN and LIN), we'd expect all 6 pins per
socket to be signals: 3× HIN + 3× LIN, with ground on another connector.

## Procedure and observations

1. Kurt probed both 2×3 gate sockets (U/V/W side and A/B/C side) for continuity to ground.
2. **On each socket, the whole row of 3 pins nearest the board edge is GND.**
3. So only **3 signal pins per socket**, which is **one signal per phase**.

## Result

One signal per phase doesn't fit the IR2101, which needs separate HIN and LIN.
I re-read the driver marking from an enhanced crop of
[the top overview](../photos/2026-12-20_top_overview.jpg). It reads
**`IR210?S`**: the 4th character is not legible, and the date/lot line is
`833P 1??2`. The earlier "IR2101S" reading was over-confident.

Two parts in the same family take one signal per phase and have the same pinout
positions (1 VCC, 2 input, 3 input, 4 COM):

| Part | Pin 2 | Pin 3 | One signal per phase by… | Internal dead-time |
|---|---|---|---|---|
| **IR2103S** | HIN | LIN-bar (inverted) | tying pins 2 + 3 together | yes, ~520 ns (to check) |
| **IR2104S** | IN | SD-bar (shutdown) | pulling SD-bar high | yes, ~520 ns (to check) |
| IR2101S | HIN | LIN | — (needs 2 signals) | none |

**Working hypothesis: IR2103S or IR2104S.** If that holds:

- **Dead-time is generated on the power board.** The MCU needs only plain PWM,
  1 signal per phase, with no complementary outputs or dead-time hardware.
- Input low means **low-side on**. With pull-downs (the `103` networks?) and nothing
  plugged in, every low side conducts. The motor is braked and there's no shoot-through. Safe.
- There's **no coast state** per phase unless an IR2104 SD-bar line is reachable.
  For a mower that's acceptable.

### Update (later the same day): the 2×3s are probably not gate drive

Kurt traced the power board further:

- The two centre 2×4 sockets, **J1D and J2D**, carry **two signals per phase**,
  one motor each. That's 6 signals per 8-pin header: HIN + LIN for 3 phases.
- **J3D** goes to the DC-DC converter (the 12 V rail).
- The 2×3 sockets **may not be used for gate drive at all**.

This **supersedes the IR2103/IR2104 hypothesis above.** Two inputs per phase
fits the **IR2101S** (HIN + LIN, no internal dead-time) again. The marking
`IR210?S` is consistent with that.

New guess for the 2×3s: **phase-voltage sensing**. On the dead controller, each
mating 2×3 (`J5DM` U V W / C B A) has a bank of resistors (`R46`–`R60`,
`R3`–`R12`, `R52`–`R57`) between it and the MCU, which looks like voltage dividers.
With a GND row, that fits back-EMF / phase-voltage feedback (unconfirmed).
A brushed-motor controller doesn't need it.

## Follow-ups

- [x] Map J1D and J2D: which pin goes to which driver's pin 2 (HIN) and pin 3 (LIN), and what the remaining 2 pins of each 2×4 are (GND? 12 V?).
  - Done 2026-12-20. See [nets-and-testpoints.md](../docs/recon/nets-and-testpoints.md).
  - **Update, later 2026-12-20:** Kurt removed the plastic housings from J1D and J2D
    and traced the remaining 2 pins:
    - **J1D: pin 3 = shunt sense, pin 6 = GND**
    - **J2D: pin 6 = shunt sense, pin 3 = GND** (mirrored, like the HIN/LIN rows)
  - The sense pins beep to GND only because they sit across a ~mΩ shunt.
  - **Numbering correction, later 2026-12-20:** with the housings off, the pads show a
    **silkscreen pin-1 circle**. It sits at the top-right in our view, on both headers,
    so the IC-style numbers above were a guess and are wrong.
    - In silkscreen numbering (odd = top row, pin 2 under pin 1), the shunt is
      **J1D-3 / J2D-4** and GND is **J1D-4 / J2D-3**.
    - The pads are where they were; only the labels change. Conversion table and new
      maps: [nets-and-testpoints.md](../docs/recon/nets-and-testpoints.md).
    - Photo: [pads with housings removed](../photos/2026-12-20_top_J1D-J2D-pads-silkscreen.jpg).
  - Not yet measured: the shunt value, using the 2 A test.
- [x] Which motor (U/V/W or A/B/C) is on J1D and which is on J2D. (J1D = A/B/C, J2D = U/V/W)
- [ ] Confirm that the 2×3 inner-row pins go to the phase nodes (through resistors?), not to the driver inputs.
- [ ] Check whether the `103` networks between J1D and J2D pull the driver inputs to GND.
- [ ] Macro photo of one driver at an angle to read the 4th character.
