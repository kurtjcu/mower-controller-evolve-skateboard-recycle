# 2026-12-22 — HIN and LIN in phase: D9/D10 solder bridge on the Nano

## Question

Why do D9 (HIN) and D10 (LIN) look in phase on the scope, when Sunday's check
showed them complementary?

## Setup

- Board state: Nano wired to J1D/J2D per [mcu-selection.md](../docs/mcu-selection.md)
- Power: Nano only. Bridge supply off for the diagnostic
- Load: none
- Instruments: Siglent DSO, 10× probes. CH1 on D9, CH2 on D10

## Expected result

Mode 1 (high-side drive, soft start): D9 high 80%, D10 high 12%, opposite
halves of the 50 µs period, 2 µs dead time on each edge.

## Procedure and observations

1. Scope, mode 1 after the soft start: both channels showed the same short
   pulse, in phase.
2. Firmware checked three ways:
   - Code walkthrough: Timer1 mode 8, COM1A = 10 (non-inverting), COM1B = 11 (inverting)
   - Independent step-through of the code against the datasheet
   - Flash read back from the Nano with avrdude: byte-identical to the mode 1 build
     (TCCR1A = 0xB0, TCCR1B = 0x11)

   All three show D9/D10 complementary.
3. Added a pin/polarity diagnostic (`TEST_MODE 2`: static A/B steps with the
   timer off, then each PWM channel alone, then both).
   - Static steps: D9 copied D10 (A: both low, B: both high) with the timer
     disconnected, so the fault was not in the timer registers.
4. Cause found: a **solder bridge between D9 and D10** on the Nano header.

## Result

A hardware short between the adjacent D9/D10 pins, not a firmware fault.
While it was there, both outputs fought each other and both gate-driver input
groups saw the same signal. With the bridge powered, that would have turned on
high and low sides together.

Lesson: when two pins look identical, test with the timer off (plain GPIO)
first. Mode 2 does this in one flash.

## Follow-ups

- [ ] Re-run mode 2 after the bridge is removed. Steps A–E should all match
      the table in `main.cpp`. This also checks that D9/D10 survived the contention.
- [ ] Check D9 to D10 resistance is open with the Nano unpowered
- [ ] Re-flash mode 1 and repeat the dead-time scope check (2 µs on every edge)
