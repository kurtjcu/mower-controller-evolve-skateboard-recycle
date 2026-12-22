# 2026-12-20 — First power-up (plan, written before power)

## Question

Does the power board power up cleanly at 42 V with no controller and no motor?
Does it produce 12 V, hold every MOSFET off, and draw only a small current?

## Setup

- Board state: power board only. No controller, no MCU, nothing on J1D/J2D/J3D or the 2×3s.
  Phase wires not connected to anything, with the ends insulated.
- **Step 1 power: 20 V adjustable bench supply, current limit 0.1–0.2 A.** No series resistor.
  Ramp up from 0 V while watching the current.
  - 20 V is enough: the LM2596 needs only ~1.5–2 V of headroom over 12 V at this light load.
  - The IR2101 UVLO releases at ≈ 8.9 V VCC (PD60043).
- **Step 2 power: 42 V / 2 A CC LED driver** (42 V = full 10S, the board's design voltage),
  with a **100 Ω ≥ 20 W wirewound in series**:
  - healthy board: ~3 V drop, so the board sees ~39 V
  - fault: current capped at ~0.4 A
  - check the driver's open-circuit voltage is ≤ 42 V first
- The 42 V / 20 A supply is kept for later load tests only.
- Instruments: 2 DMMs (one in series for current, or across the 100 Ω: I = V/100).
- Safety ([SAFETY.md](../docs/SAFETY.md)):
  - **check polarity** before connecting
  - bulk caps hold charge after power-off: measure before touching
  - scope ground only on GND/COM, never on a phase node or HO

## Pre-checks (unpowered)

- [ ] Clean the green corrosion on the U1D middle lead (GND). Re-inspect the joint.
- [ ] Inspect the J2D joints (rework residue) for bridges.
- [ ] Resistance between the battery leads (+ to −): should climb as the caps charge from the meter, not read a dead short.
- [ ] Resistance from each phase pad to battery + and to −: no near-0 Ω readings (that would be a shorted MOSFET).
- [ ] The LED driver alone, no load: output **≤ 42 V**, with no overshoot on switch-on.

## Expected result

| Measurement | Where | Expect |
|---|---|---|
| Supply current (steady) | series meter / across 100 Ω | **tens of mA** (LM2596 + 6× IR2101 quiescent, + R dividers) |
| Bus voltage | battery + to − on the board | step 1: 20 V. Step 2: ~39 V (42 V minus the resistor drop) |
| 12 V rail | J3D 12 V pin, or C100 | **12 V ± 0.5 V** |
| Driver VCC | each IR2101 pin 1 to pin 4 | 12 V |
| Low-side gate | each IR2101 pin 5 (LO) to pin 4 (COM) | **~0 V** |
| High-side gate | each IR2101 pin 7 (HO) to pin 6 (VS) | **~0 V** |
| Phase pad | each phase pad to battery − | floats somewhere between 0 and bus (dividers, leakage). **Not** a hard 0 V or full bus with current flowing |
| Heat | MOSFET heatsink, U1D, resistor | nothing warm (U1D slightly warm is OK) |

Inputs are held low by the IR2101's **internal pull-downs** (datasheet block
diagram), and possibly by the RN 10 kΩ arrays. So all 12 MOSFETs should be off.

## Stop conditions

Switch off immediately if:
- the current climbs past ~100 mA (or the 100 Ω gets hot)
- the bus voltage collapses
- there's any smell, smoke or heat on the heatsink
- the 12 V rail is missing, or above 13 V

## Procedure and observations

### Step 1: 20 V bench supply, current-limited

1. Powered at **20 V**. Supply current at rest: **5 mA** (0.1 W).
   - Consistent with the LM2596's own quiescent current (~5 mA typ) + 6 × IR2101
     I_QCC (150 µA typ each, PD60043). No shorts, no MOSFET conducting.
   - The plan's "tens of mA" was an overestimate.
   - The bootstrap supplies (VB) aren't charged yet, because LO has never been on. That's expected.
2. **J3D measured live** (pin 1 = top-left, row by row):
   - pin 1 = supply (VBUS, 20 V)
   - pin 2 = nothing (NC?)
   - pins 3 and 4 = **12 V**, fed by two separate thick traces
   - pins 5–8 = GND

   **The 12 V rail is up.** Map recorded in [nets-and-testpoints.md](../docs/recon/nets-and-testpoints.md).
3. **Static high-side test, no load.** 12 V from J3D was fed through a series
   resistor: a LIN pulse first, then HIN held high. The phase voltage was measured
   to GND.
   - The phase went to the **supply rail (20 V)** at first.
   - It then **dropped fairly quickly to about 9 V** and settled there.
   - The input trigger path works: J-header → IR2101 → high-side MOSFET.
   - **Explanation (inferred, not yet measured):**
     - The bootstrap cap discharges through the driver's quiescent current, so
       the full gate drive only lasts milliseconds.
     - Once the phase falls below about 11 V, the bootstrap diode (RS1M) forward
       biases and feeds the gate straight from the 12 V rail. The gate ends up
       at about 12 − 0.7 ≈ 11.3 V absolute.
     - The MOSFET then works as a source follower, so the phase sits at about
       11.3 V − V_th, which gives ≈ 9 V. That implies V_th ≈ 2–3 V.
   - **To confirm:** HO (driver pin 7) to GND should read about 11.3 V, and HO to
     VS (pin 7 to pin 6) should read about 2–3 V.
   - **Implication:** holding the high side on steadily is not usable. With a
     load, the MOSFET would sit half-on and overheat. This is the practical
     reason the MVP runs at 75% PWM, not 100%.

4. **All 6 half-bridges tested statically** (U, V, W, A, B, C), using the same
   method as step 3. Every phase behaved as expected. This was reported as a
   single result, not phase by phase. The checks were:
   - LIN high pulled the phase to about 0 V
   - HIN high (after a LIN pulse) reached the rail, then settled at about 9 V
   - idle current returned to normal afterwards

## Result

**Pass at 20 V.**
- The 12 V rail is up, and idle draw is 5 mA.
- All 6 gate drivers and all 12 MOSFETs switch on command from the J1D/J2D
  inputs.
- The board's switching stage is usable.

Still open before running a load at 12S:
- the MOSFET V_ds rating
- the U1D ground-lead corrosion
- which of pins 3/6 is the shunt sense (not needed for the MVP)

Step 2 (42 V via 100 Ω) has not been run yet.

## Next

**Update after step 4:** the static single-input tests are done at 20 V. The next
stage is MCU-driven PWM into one half-bridge at 20 V:
1. low side only first
2. then HIN and LIN alternately, with a dead time between them
3. then a resistive load
4. then all six half-bridges paralleled with the motor, still on the bench supply

12S waits on the V_ds check. The original plan is below.

If step 1 (20 V) is clean, do step 2 (42 V via 100 Ω). Then remove the 100 Ω,
repeat at the full 42 V, and move to
**single-input tests**. Drive one LIN high (5 V through 1 kΩ) and check that LO
goes to 12 V and the phase pad pulls to battery −. Low side first, so the
bootstrap cap charges before any HIN test. Never drive HIN and LIN of the same
phase together.
