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

**Pin numbering (as measured, used for J1D, J2D and J3D):** hold the board component side up
with the **U/V/W edge at the bottom** and A/B/C at the top. That's
[the top photo](../../photos/2026-12-20_top_overview.jpg) turned 90° anticlockwise. Each 2×4
header then lies as **2 rows of 4**. Number it **IC-style, round the header** (Kurt):

```
   1   2   3   4      top row, left → right
   8   7   6   5      bottom row, right → left (pin 8 is under pin 1)
```

### Gate-driver orientation (from the top photo, Kurt's orientation)

The driver chips aren't all the same way round. Locate pins by the **pin-1 dot**, never
by position:

| Driver | Pin-1 dot | Pins 1–4 (VCC, HIN, LIN, COM) |
|---|---|---|
| A | bottom-left (text upright). **Confirmed:** the bottom-right corner (pin 4) beeps to GND | bottom edge, left → right |
| U, W (V unreadable, assumed the same) | **top-right** (text upside down). **Confirmed on U:** the top-left corner (pin 4) beeps to GND | **top edge, right → left** |

On U/V/W, the "top-left middle" pin is **pin 3 = LIN**, not pin 2.

| Socket | Pin | Net (driver + pin) | Phase / role | Measured how |
|---|---|---|---|---|
| J2D | 1 | **U LIN** (U driver pin 3) | U | continuity + orientation check (Kurt) |
| J2D | 2 | **V LIN** (V driver pin 3) | V | continuity + orientation check (Kurt) |
| J2D | 3 | **GND** | | continuity (Kurt) |
| J2D | 4 | **W LIN** (W driver pin 3) | W | continuity + orientation check (Kurt) |
| J2D | 5 | **W HIN** (W driver pin 2) | W | continuity + orientation check (Kurt) |
| J2D | 6 | **GND** | | continuity (Kurt) |
| J2D | 7 | **V HIN** (V driver pin 2) | V | continuity + orientation check (Kurt) |
| J2D | 8 | **U HIN** (U driver pin 2) | U | continuity + orientation check (Kurt) |

**J2D serves the U/V/W motor.** Each phase is a pin and the pin opposite it:

```
   1 U LIN   2 V LIN   3 GND   4 W LIN      ← top row
   8 U HIN   7 V HIN   6 GND   5 W HIN      ← bottom row
```

> **Hypothesis (Kurt): one of the "GND" pins (3 or 6) on each of J1D/J2D is actually the
> shunt current-sense line.** A sense tap on the bridge side of a ~mΩ wire shunt beeps
> to GND on a continuity tester, so it would look like GND. This fits the controller's LM358
> next to `J1DM`, and one shunt loop per motor.
> **Test:** board unpowered. Bench supply in CC at ~2 A (≤ 3 V limit) across one shunt
> loop's ends. Measure mV from battery − to pin 3 and to pin 6. ~0 mV = true GND, a few mV =
> sense. R_shunt = V/I.

**J2D complete and confirmed (2026-12-20).** The first pass logged the top row as HIN,
because the U/V/W drivers' "top-left middle" pin was taken as pin 2. Those chips are
rotated 180°, and Kurt confirmed the U driver's top-left corner pin beeps to GND
(= pin 4, COM). So that middle pin is pin 3 (LIN), and the table above is corrected.

(An earlier note had 4 + 6 as GND. Kurt corrected it to 3 + 6.)
| J1D | 1 | **A HIN** (A driver pin 2) | A | continuity + orientation check (Kurt: A's bottom-right corner = pin 4 beeps to GND) |
| J1D | 2 | | | |
| J1D | 3 | **GND** | | continuity (Kurt) |
| J1D | 4 | | | |
| J1D | 5 | | | |
| J1D | 6 | **GND** | | continuity (Kurt) |
| J1D | 7 | | | |
| J1D | 8 | **A LIN** (A driver pin 3) | A | continuity + orientation check (Kurt) |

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
