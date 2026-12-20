# Nets and test points

Traced connections, written as we go. Measure **unpowered** (continuity/diode
mode) unless the row says otherwise.

## Nets

| Net name (ours) | Connects | Measured how | Notebook entry |
|---|---|---|---|
| GND | | | |
| VBUS | | | |
| | | | |

## Power-board sockets (female)

Source: [gate socket notebook](../../lab-notebook/2026-12-20-gate-socket-ground-pins.md) (Kurt's traces).

| Socket | Pins | Carries | Status |
|---|---|---|---|
| J1D 2×4 | 6 + 2 | **Gate drive, one motor**: HIN + LIN for 3 phases, plus 2 pins TBD | traced (Kurt). Pin order TBD |
| J2D 2×4 | 6 + 2 | **Gate drive, the other motor**: same | traced (Kurt). Pin order TBD |
| J3D 2×4 | 8 | **1 = VBUS (raw battery), 2 = NC?, 3 + 4 = +12 V (two thick traces), 5–8 = GND** | measured live at 20 V (Kurt, 2026-12-20) |
| 2×3 bottom left | 3 + 3 | Edge row = GND. Inner row = 3 signals: phase-voltage sense? | GND row measured. Signals TBD |
| 2×3 bottom right | 3 + 3 | Same | as above |

### What the top photo shows (2026-12-20)

- Silkscreen: **J2D is the left** 2×4 (the U/V/W side) and **J1D the right** (the A/B/C side).
- Bundles of 2–3 parallel traces run from the U/V/W drivers toward J2D, and from the A/B/C
  drivers toward J1D. So the hypothesis is **J2D = U/V/W motor, J1D = A/B/C motor**.
- Both are **SMD headers**. The pads are under the header bodies, and several traces drop into
  vias, so pin-level mapping from the photo isn't reliable.
- 4× `103` resistor networks (4 × 10 kΩ each = 16 resistors) sit between the two headers,
  with pads on the header signal lines. Probably pull-downs on the 12 driver inputs.

### Meter check sheet (unpowered, continuity mode)

IR2101 SOIC-8 pin 1 is at the dot. Pins 1–4 are down one side (VCC, HIN, LIN, COM),
and pins 5–8 come back up the other (LO, VS, HO, VB).

| # | Probe | Expect | Settles |
|---|---|---|---|
| 1 | Driver U pin 2 → each J2D pad | one pad beeps | U HIN pin |
| 2 | Driver U pin 3 → each J2D pad | one pad beeps | U LIN pin |
| 3–6 | Same for drivers V and W | | V/W HIN/LIN pins |
| 7–12 | Same for drivers A, B and C against J1D | | A/B/C HIN/LIN pins |
| 13 | Spare 2 pads of each header → GND (battery −) | beep = GND | spare pins |
| 14 | Spare 2 pads → driver pin 1 (VCC 12 V) | beep = 12 V | spare pins |
| 15 | Any header signal pad → GND, **resistance mode** | ~10 kΩ = pull-down present | idle safety |
| 16 | Same pad → 12 V, resistance mode | ~10 kΩ = pull-up (bad: would turn the MOSFET on at idle) | idle safety |

If a driver input doesn't beep to J2D, try J1D. The motor split hypothesis may
be wrong.

### J3D pin map (measured)

Same numbering convention as below (U/V/W edge at the bottom): 1 = top-left, 2 = top-right, row by row.

| Pin | Net | Notes |
|---|---|---|
| 1 | **VBUS**, raw battery | Up to 50.4 V on 12S. **Never let it reach an MCU pin.** Usable for bus-voltage sense through a divider (it fed the controller's `PSEN`, likely) |
| 2 | NC? | nothing measured |
| 3 | +12 V | thick trace from U1D |
| 4 | +12 V | thick trace from U1D |
| 5–8 | GND | |

### J1D / J2D pin map (to fill in)

**Pin numbering (as measured, used for J2D and J3D):** hold the board component side up
with the **U/V/W edge at the bottom** and A/B/C at the top. That's
[the top photo](../../photos/2026-12-20_top_overview.jpg) turned 90° anticlockwise, with the
Nichicon caps on the left (inferred; confirm). Number each header's sockets row by row
from the top: 1 = top-left, 2 = top-right, 3 = second-row left, … 8 = bottom-right.

| Socket | Pin | Net (driver + pin) | Phase / role | Measured how |
|---|---|---|---|---|
| J2D | 1 | **U HIN** (U driver pin 2) | U | continuity (Kurt) |
| J2D | 2 | **V HIN** (V driver pin 2) | V | continuity (Kurt) |
| J2D | 3 | **GND** | | continuity (Kurt) |
| J2D | 4 | **W HIN** (W driver pin 2) | W | continuity (Kurt) |
| J2D | 5 | **W LIN** (W driver pin 3) | W | continuity (Kurt) |
| J2D | 6 | **GND** | | continuity (Kurt) |
| J2D | 7 | **V LIN** (V driver pin 3) | V | continuity (Kurt) |
| J2D | 8 | **U LIN** (U driver pin 3) | U | continuity (Kurt) |

**J2D is complete. It serves the U/V/W motor.** The pairs are mirror-symmetric:

```
          (U/V/W edge at the bottom; numbering row by row from the top)
   pin 1  U HIN   |  pin 2  V HIN
   pin 3  GND     |  pin 4  W HIN
   pin 5  W LIN   |  pin 6  GND
   pin 7  V LIN   |  pin 8  U LIN
```

HINs are on 1, 2, 4. LINs are on 8, 7, 5 (each mirrors its HIN, i.e. pin 9 − n). GND is on 3 and 6.
(An earlier note had 4 + 6 as GND. Kurt corrected it to 3 + 6.) J1D (A/B/C) is expected to
follow the same pattern. **Verify it; don't assume.**
| J1D | 1 | | | |
| J1D | 2 | | | |
| J1D | 3 | **GND** | | continuity (Kurt) |
| J1D | 4 | | | |
| J1D | 5 | | | |
| J1D | 6 | **GND** | | continuity (Kurt) |
| J1D | 7 | | | |
| J1D | 8 | | | |

## Gate-driver pin map (IR2101S, likely)

| Driver pin | Function | Connected to | Notes |
|---|---|---|---|
| 1 | VCC | 12 V | |
| 2 | HIN | J1D/J2D pin TBD | high-side input |
| 3 | LIN | J1D/J2D pin TBD | low-side input |
| 4 | COM | GND | |
| 5 | LO | low-side gate | |
| 6 | VS | phase node | |
| 7 | HO | high-side gate | |
| 8 | VB | bootstrap (RS1M + cap) | |

## Test points and voltages (powered)

| Point | Expected | Measured | Supply V / current limit | Date | Notebook entry |
|---|---|---|---|---|---|
| | | | | | |
