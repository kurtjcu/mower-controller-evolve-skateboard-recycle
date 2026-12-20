# 2026-12-20 — First power-up (plan, written before power)

## Question

Does the power board power up cleanly at 42 V with no controller and no motor?
Does it produce 12 V, hold every MOSFET off, and draw only a small current?

## Setup

- Board state: power board only. No controller, no MCU, nothing on J1D/J2D/J3D or the 2×3s.
  Phase wires not connected to anything, with the ends insulated.
- Power: **42 V / 2 A constant-current LED driver** (42 V = full 10S, the board's design voltage).
  A 42 V / 20 A supply is also available. **Keep it for load tests.** The
  first power-up draws tens of mA, so a higher limit only adds energy into a
  fault. Exception: if the 20 A unit has an *adjustable* current limit, set it to
  0.1–0.2 A and use that instead of the 2 A driver + resistor.
- Limiter: **100 Ω, ≥ 20 W wirewound in series** with the positive lead for the first power-up.
  - Healthy board: draws tens of mA, so a ~3 V drop and the board sees ~39 V.
  - Fault: current is capped at ~0.4 A, not 2 A.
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
| Bus voltage | battery + to − on the board | ~39 V (42 V minus the resistor drop) |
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

_(Fill in during the session.)_

## Result

_(Fill in after.)_

## Next

If clean: remove the 100 Ω, repeat at the full 42 V supply, then move to
**single-input tests**. Drive one LIN high (5 V through 1 kΩ) and check that LO
goes to 12 V and the phase pad pulls to battery −. Low side first, so the
bootstrap cap charges before any HIN test. Never drive HIN and LIN of the same
phase together.
