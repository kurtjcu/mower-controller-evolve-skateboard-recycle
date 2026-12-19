# Bench safety

Rules for every session on the board. If a test needs to break one, write down
why in the lab notebook *before* doing it.

## Power

- **Never connect the skateboard battery pack for early testing.** Use a bench
  supply with the **current limit set low** (start at 100–200 mA) and raise it
  deliberately.
- Bring the voltage up slowly from 0 V and watch the current. A sudden jump
  means stop.
- Put a fuse inline whenever a real battery is eventually used.
- Lithium packs: never puncture, short, or charge an unknown or damaged pack.
  Store and charge on a non-flammable surface.

## Stored energy

- The bulk capacitors on the DC bus can hold a dangerous charge long after
  power is removed. **Measure the bus voltage before touching it.** Discharge
  through a resistor (e.g. 100 Ω, 5 W+) — never with a screwdriver.

## Measurement

- **Scope ground is earth ground.** Clipping a mains-earthed scope's ground
  lead onto a switch node or a high-side gate shorts it to earth. Use a
  differential probe, an isolated scope, or only ground-referenced measurements
  (low-side gate, shunt, logic).
- Probe with the board unpowered wherever possible (continuity, diode mode,
  resistance) before probing live.

## Switching tests

- First switching tests use a **resistive or lamp load**, not a motor.
- A shoot-through (both MOSFETs of a half-bridge on at once) will destroy the
  bridge. Confirm dead-time and complementary PWM on a scope **with the bus
  unpowered** (gate-driver supply only) before applying bus voltage.
- Keep a hand on the supply's output switch, or wire an e-stop.

## Mower-specific (later)

- Blade motors kill. Remove the blade or disconnect the blade drive while
  developing the controller.
- The controller must fail **off**: loss of the control signal, a reset, or a
  brown-out must all stop the motor.
