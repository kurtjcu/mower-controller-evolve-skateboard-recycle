# Nets and test points

> Diagrams of the layout, signal flow and header pinouts: [board-diagrams.md](board-diagrams.md).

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
| J1D 2×4 | 6 + 2 | **Gate drive, A/B/C motor**: HIN + LIN ×3, pin 3 = shunt sense, pin 4 = GND (J2D is the other way round) | **mapped** (below) |
| J2D 2×4 | 6 + 2 | **Gate drive, U/V/W motor**: same, but mirrored | **mapped** (below) |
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

**Pin numbering: silkscreen-based (corrected 2026-12-20).** Hold the board component side up
with the **U/V/W edge at the bottom** and A/B/C at the top. That's
[the top photo](../../photos/2026-12-20_top_overview.jpg) turned 90° anticlockwise. Each 2×4
header then lies as **2 rows of 4**.

- With the housings removed, the pads show a **silkscreen pin-1 circle**. It is on the
  same corner of both J1D and J2D: in this view, the **top-right pad**.
- The pins are numbered the standard dual-row way, **odd along the top row and even along
  the bottom row**, with pin 2 under pin 1:

```
   7   5   3   1      top row      (pin 1 = silkscreen circle, top-right)
   8   6   4   2      bottom row
```

- **Why this scheme is right:** it makes every pair `(1,2) (3,4) (5,6) (7,8)` one phase,
  or the shunt/GND pair. Odd/even then splits cleanly into HIN/LIN.
- That's what you'd expect if a designer numbered the header properly.
- **Confirmed by Kurt on the board (2026-12-20):** the pin-1 circle is at the top-right
  in this view, and the numbering above is correct.

> **Superseded: IC-style numbering (used until 2026-12-20).** Earlier tables counted the top row
> 1-2-3-4 left → right and the bottom row 8-7-6-5. Pin 1 was taken at the top-left. That was
> a guess, before the silkscreen was visible. Convert old notebook references with:
>
> | Old (IC-style) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
> |---|---|---|---|---|---|---|---|---|
> | **Real (silkscreen)** | 7 | 5 | 3 | 1 | 2 | 4 | 6 | 8 |
>
> The nets are unchanged; only the labels change. Old 3 and old 8 keep their numbers. **J3D** was
> counted with the old scheme too, and its pads haven't been checked against a silkscreen
> marker yet (unconfirmed).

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
Pin numbers are **silkscreen-based** (see above). The "old" column is the superseded IC-style label.

| Socket | Pin | Old | Net (driver + pin) | Phase / role | Measured how |
|---|---|---|---|---|---|
| J2D | 1 | 4 | **W LIN** (W driver pin 3) | W | continuity + orientation check (Kurt) |
| J2D | 2 | 5 | **W HIN** (W driver pin 2) | W | continuity + orientation check (Kurt) |
| J2D | 3 | 3 | **GND** | | continuity + trace under the removed header housing (Kurt, 2026-12-20) |
| J2D | 4 | 6 | **SHUNT sense, U/V/W bridge** | | trace under the removed header housing (Kurt, 2026-12-20). Beeps to GND because it's across a ~mΩ shunt |
| J2D | 5 | 2 | **V LIN** (V driver pin 3) | V | continuity + orientation check (Kurt) |
| J2D | 6 | 7 | **V HIN** (V driver pin 2) | V | continuity + orientation check (Kurt) |
| J2D | 7 | 1 | **U LIN** (U driver pin 3) | U | continuity + orientation check (Kurt) |
| J2D | 8 | 8 | **U HIN** (U driver pin 2) | U | continuity + orientation check (Kurt) |

**J2D serves the U/V/W motor.** Each phase is an odd/even pair, with **odd = LIN, even = HIN**:

```
   7 U LIN   5 V LIN   3 GND     1 W LIN      ← top row (pin 1 = silkscreen circle)
   8 U HIN   6 V HIN   4 SHUNT   2 W HIN      ← bottom row
```

> **Resolved (Kurt, 2026-12-20, by tracing with the header housings removed):**
> **J1D: pin 3 = shunt sense, pin 4 = GND. J2D: pin 4 = shunt sense, pin 3 = GND**
> (silkscreen numbering). The 2 A test below is still useful to measure R_shunt.
>
> ⚠ **Never connect a shunt-sense pin to GND or to MCU ground.** It sits on the bridge
> side of the shunt. Tying it to ground puts the header pin and its thin trace in
> parallel with the shunt, so they carry part of the motor current and can burn.
>
> **Hypothesis (Kurt, now confirmed above): one of the "GND" pins (3 or 6) on each of
> J1D/J2D is actually the shunt current-sense line.** A sense tap on the bridge side of a ~mΩ wire shunt beeps
> to GND on a continuity tester, so it would look like GND. This fits the controller's LM358
> next to `J1DM`, and one shunt loop per motor.
> **Test:** board unpowered. Bench supply in CC at ~2 A (≤ 3 V limit) across one shunt
> loop's ends. Measure mV from battery − to the shunt-sense pin. R_shunt = V/I.
>
> **Shunt position (Kurt, 2026-12-20): low-side, from the bridge return to GND.**
> One shunt per motor bridge. Not yet confirmed by measurement.
> - **In MVP wiring option B (motor − to battery −):**
>   - While the high side is on, the motor current bypasses the shunt.
>   - It only carries the freewheel current through the low side. That current
>     flows from GND up into the bridge, so the sense voltage is **negative**.
>   - An ATmega ADC can't read it, and an input below −0.5 V is out of spec.
> - **Option if current sensing is added later (option B-low; not the MVP, which stays
>   option B with no current sense):** wire the motor from battery + to the
>   paralleled phases (low-side drive).
>   - The low side becomes the drive switch, so the shunt reads a **positive**
>     motor current during LIN on-time. The high side carries the freewheel
>     current.
>   - The bootstrap caps recharge on every drive pulse.
>   - The firmware duty maps to LIN, not HIN.
>   - With paralleled bridges, the current splits across both motor shunts.
> - **Either way:** the signal is only a few mV per 10 A at ~mΩ, so it needs
>   amplification. The original controller had an LM358 for this. Alternatively,
>   use an external Hall sensor (ACS758) in the motor lead.

**J2D complete and confirmed (2026-12-20).** The first pass logged the top row as HIN,
because the U/V/W drivers' "top-left middle" pin was taken as pin 2. Those chips are
rotated 180°, and Kurt confirmed the U driver's top-left corner pin beeps to GND
(= pin 4, COM). So that middle pin is pin 3 (LIN), and the table above is corrected.

(An earlier note had 4 + 6 as GND. Kurt corrected it to 3 + 6. Both of those are old IC-style numbers.)

### J1D (A/B/C motor): complete

| Socket | Pin | Net (driver + pin) | Phase | Measured how |
|---|---|---|---|---|
| Socket | Pin | Old | Net (driver + pin) | Phase | Measured how |
|---|---|---|---|---|---|
| J1D | 1 | 4 | **C HIN** | C | continuity (Kurt: same pattern as A) |
| J1D | 2 | 5 | **C LIN** | C | continuity (Kurt: same pattern) |
| J1D | 3 | 3 | **SHUNT sense, A/B/C bridge** | | trace under the removed header housing (Kurt, 2026-12-20) |
| J1D | 4 | 6 | **GND** | | continuity + trace under the removed header housing (Kurt, 2026-12-20) |
| J1D | 5 | 2 | **B HIN** | B | continuity (Kurt: "same pattern as A") |
| J1D | 6 | 7 | **B LIN** | B | continuity (Kurt: same pattern) |
| J1D | 7 | 1 | **A HIN** (A driver pin 2) | A | continuity + orientation check (Kurt: A's bottom-right corner = pin 4 beeps to GND) |
| J1D | 8 | 8 | **A LIN** (A driver pin 3) | A | continuity + orientation check (Kurt) |

### Both headers at a glance (silkscreen numbering, U/V/W edge at the bottom)

```
J1D (A/B/C)                                J2D (U/V/W)
 7 A HIN  5 B HIN  3 SHUNT  1 C HIN         7 U LIN  5 V LIN  3 GND    1 W LIN
 8 A LIN  6 B LIN  4 GND    2 C LIN         8 U HIN  6 V HIN  4 SHUNT  2 W HIN
                            ^ pin 1 = silkscreen circle (top-right on both)
```

**Each phase is an odd/even pair: (1,2) (5,6) (7,8). (3,4) is the shunt/GND pair.**
- On J1D, **odd = HIN and even = LIN**.
- On J2D it's the reverse: **odd = LIN, even = HIN**. Its shunt/GND pair is swapped too.

Wire from these tables, not from a pattern.

**MVP grouping (option B, all 6 half-bridges in parallel):**
- **HIN group:** J1D 1, 5, 7 + J2D 2, 6, 8, driven by one PWM signal
- **LIN group:** J1D 2, 6, 8 + J2D 1, 5, 7, driven by the complementary signal with dead-time
- **Ground for the MCU:** J3D 5–8. **J1D-4 and J2D-3 are true GND.** Use them as a
  ground wire run alongside the signal wires to each header. Never use J1D-3 or J2D-4
  (shunt sense)

## Gate-driver pin map (IR2101S, confirmed)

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
