# Design notes — BLDC bridge → brushed DC driver

Working notes on the approach. Options stay open until recon gives us evidence.

## Electrical idea

A brushed DC motor sits between two half-bridge outputs (phases A and B):

```
        VBUS                VBUS
         |                   |
       [HA]                [HB]
         |----(  M  )--------|
       [LA]                [LB]
         |                   |
        GND                 GND
```

| State | HA | LA | HB | LB | Result |
|---|---|---|---|---|---|
| Forward drive | PWM | !PWM | off | on | current A→B |
| Reverse drive | off | on | PWM | !PWM | current B→A |
| Brake | off | on | off | on | motor shorted through low sides |
| Coast | off | off | off | off | freewheel through body diodes |

With IR2101 drivers (HIN + LIN per phase on J1D/J2D), each column above maps
straight onto driver inputs: HA = HIN, LA = LIN. All four states, including
coast, are available. With pull-downs on every input and the MCU absent, all
MOSFETs are off: coast, and safe.

## Option A: 3 + 3 paralleled H-bridge (reversible)

The board has **6 half-bridges**: U/V/W (motor 1 side) and A/B/C (motor 2 side).
Using only two of them would run each one at full motor current while four sit
idle. Instead, tie each motor's three phases together:

```
   U ─┐                      ┌─ A
   V ─┼── leg 1 ──( M )── leg 2 ──┼─ B
   W ─┘                      └─ C
```

- **Leg 1** = U ∥ V ∥ W, **leg 2** = A ∥ B ∥ C. Each half-bridge then carries
  about ⅓ of the motor current, and the conduction loss per device drops to
  about 1/9 (I²R).
- The truth table above applies unchanged, with HA = U/V/W high sides together,
  LA = U/V/W low sides together, and so on.
- The heat is spread over every MOSFET on the shared heatsink.

### Rules for paralleling safely

1. **One PWM signal per gate group.** All three HINs of a leg get the *same*
   signal, and likewise all three LINs, so the edges line up. Driving them from
   three separate timer channels risks one half-bridge switching early and
   taking the whole transient.
2. **Dead-time is ours to make.** The IR2101 has none (general knowledge;
   confirm on the datasheet), so the MCU's complementary PWM must insert it.
   Measure it at HO/LO on a scope with only the 12 V gate supply up, before any
   bus power. See [SAFETY.md](SAFETY.md).
3. **Symmetric output links.** Join the U, V and W pads with short wires of the
   same length and gauge (or a busbar) to one motor terminal. Unequal links
   force unequal current sharing, especially during switching.
4. **Sharing is good in conduction, weaker in switching.** MOSFET Rds(on) rises
   with temperature, which pushes current away from a hot device. Switching
   transients don't self-balance, so they depend on rules 1 and 3. Keep the PWM
   frequency moderate (~16–20 kHz) to limit switching loss.
5. **Current sensing.** The per-motor wire shunts (if that's what they are)
   would then measure leg 1 and leg 2 bridge currents. That's enough for
   overcurrent trip and current limiting. Confirm where they sit first.
6. **Prove one half-bridge, then a leg, then the pair.** Never commission all
   six at once.

### Capacity: measure it in-circuit

The MOSFETs stay on the heatsink, unidentified. Capacity comes from
measurement: Rds(on) per half-bridge from the voltage drop at a known current,
then staged load tests with a heatsink temperature probe. For scale, 500 W at a ~42 V (10S)
pack is about 12 A per motor continuous, with launch peaks far higher.

| Input | Value | Source |
|---|---|---|
| Rds(on) per half-bridge | TBD | in-circuit drop at a known current |
| Thermal limit | TBD | staged load test with a heatsink probe |
| Pack voltage | TBD | |
| Mower motor rated V / A / stall A | TBD | motor plate |
| Per-half-bridge current (motor A ÷ 3) | TBD | |

## Option B: single-ended (one direction), 6 half-bridges in parallel

Kurt's proposal: drive the phases high and connect the motor's negative to
ground. This is a **synchronous buck converter with the motor as its load**:

```
 U V W A B C ── all tied ──(+ M −)── power GND (battery −)
```

| State | All HIN | All LIN | Result |
|---|---|---|---|
| Drive | PWM, duty = speed (≤ ~95–98 %) | complement of HIN, with dead-time (or held low, so the body diodes freewheel) | motor sees duty × VBUS |
| Brake | low | high | motor shorted through the low sides: dynamic braking |
| Coast / idle | low | low | all off. Pull-downs hold this when the MCU is absent |

- **Never hold HIN steadily high.** The IR2101 high side runs off a bootstrap
  capacitor that recharges only while LO is on. At 100 % duty the high-side
  gate voltage sags, and the MOSFET goes partly on and overheats. Cap the duty
  below about 95–98 % (exact value TBD from the bootstrap cap and PWM frequency).
- **Use all six half-bridges**, not three. Tie U/V/W/A/B/C together. Each
  on-time then shares the current across 6 high sides and each off-time across
  6 low sides. That's lower per-device conduction loss than the 3 + 3 H-bridge.
  The paralleling rules in option A (same gate signal, symmetric links) still apply.
- **The motor negative goes to the power ground**, with a heavy wire. Never to
  the header GND pins. Where it lands relative to the R2D shunts decides what the
  sensing sees:
  - **bridge side of the shunts:** the drive (on-time) current flows through them
  - **directly to battery −:** only the freewheel current does

  Trace the shunt position before choosing.
- **Gains:** simpler control, braking still available, lowest loss.
- **Loses:** reverse.
- **Fails on:** a shorted high-side MOSFET runs the motor flat out with
  no way to stop it from the controller. Add a fuse and a contactor or
  e-stop in battery positive. This is essential with a blade fitted.

**Operating target (Kurt): 60–80 % duty.** That rules out a plain relay or SSR,
which only switch on/off and are far too slow to PWM at 16–20 kHz. It also
means:
- the bootstrap duty ceiling is a non-issue at 80 % maximum
- the freewheel interval is 20–40 % of each cycle, so synchronous rectification
  (switching LIN on rather than using body diodes) is worth it
- the firmware should **ramp the duty** from 0 to the setpoint over 1–2 s (soft start), to
  limit the blade motor's start-up current

### Pack and motor (Kurt, 2026-12-20)

- **Motor:** brushed, from an old **Ryobi 36 V** mower. It has already run well on a
  **10S LiPo** (≈ 37 V nominal, 42 V full, "a little over original").
- **Pack available:** a **12S LiPo** (50.4 V full, 44.4 V nominal). Kurt doesn't want
  to over-volt the motor.
- **So: make 12S look like 10S.** Voltage-compensated duty:
  `duty = V_target / V_bus`, with V_target ≈ 37–40 V and a **hard ceiling of 42 V
  effective**.

  | 12S state | V_bus | duty for 37 V | duty for 42 V |
  |---|---|---|---|
  | full | 50.4 V | 73 % | 83 % |
  | nominal | 44.4 V | 83 % | 95 % |
  | ~3.5 V/cell | 42 V | 88 % | ~95 % (ceiling) |

- **LiPo low-voltage cutoff** at ≈ 3.5 V/cell = **42 V** bus. The firmware stops
  driving, and the duty headroom runs out at about the same point.
- Requires a **bus-voltage ADC channel** (divider sized for 50.4 V max + margin).

### MVP: fixed duty (Kurt, 2026-12-20)

Keep the first build simple: **no voltage compensation.** Fixed **75 % duty**:

| 12S state | V_bus | Motor sees |
|---|---|---|
| full | 50.4 V | 37.8 V (≈ 10S nominal) |
| nominal | 44.4 V | 33.3 V |
| ~3.5 V/cell | 42 V | 31.5 V |

It never exceeds what the motor ran on with 10S. The motor just slows a little
as the pack drains. The upper bound is 83 % (= 42 V at a full pack).

MVP feature set:
- **option B** wiring (motor + to all 6 paralleled phases, motor − to battery −,
  HIN = drive), synchronous rectification
- PWM 31.4 kHz (Timer2, D11/D3; was 20 kHz on D9/D10 until D9 was damaged 2026-12-22). The bench firmware uses **80 %** (40.3 V on a full 12S). The 75 % above
  is the conservative alternative
- **soft-start ramp**, 0 → setpoint over 3 s (was 10 s; Kurt, 2026-12-28)
- **no enable input (Kurt):** the motor starts (soft ramp) as soon as the
  controller is powered. On/off is the power switch / e-stop. An MCU reset leaves
  all inputs low, so the bridge is off
- hardware: **DC breaker in the battery lead** (replaces the fuse, and is the
  power switch) plus an **e-stop/contactor**, and a **plug-in LiPo cell
  alarm** on the balance lead (instead of a firmware LVC)

Deferred: voltage-compensated duty, firmware LVC, current limiting, braking.

### Protection: DC breaker in the battery lead (Kurt, 2026-12-27)

Moved from the motor lead (2026-12-22). It now also does the fuse's job.

**Part:** Deta **6665-20B**, a 20 A, 2-pole **DC** miniature circuit breaker
(Deta sells it for solar PV; max voltage 240 V per
[Deta's product page](https://detaelectrical.com.au/products/miniature-circuit-20a-dc-breaker-2p)).
"20B" suggests a **B trip curve**. That's inferred from the part number, so
confirm it on the label **(unconfirmed)**.

**Where:** between the battery and the controller, inside the case, with the
toggle reachable from outside.

**Why there, not in the motor lead:** a fault inside the controller (a shorted
MOSFET, or shoot-through) draws from the battery without passing through the
motor lead. In the battery lead, one breaker covers the controller and the motor.

**Why it must be DC-rated:**
- The battery current is DC and never reaches zero.
- An AC-only breaker relies on the current passing through zero to put out the
  arc. At 50 V DC it may not interrupt.
- An AC kA rating (e.g. "10 kA") says nothing about DC breaking.

**Why 20 A, B curve:**
- Rough mowing current at 80 % duty on 12S (~40 V), from published mower data
  and generic 36 V motors. Not measured on this motor **(unconfirmed)**:

  | Condition | Current |
  |---|---|
  | Blade spinning, not cutting | 3–6 A |
  | Normal mowing | 5–12 A |
  | Thick grass, in bursts | 15–20 A |
  | Jammed blade, stalled | likely 100 A or more |

- These are motor currents. The breaker sees battery current, which is roughly
  duty × motor current: at 80 % duty, 20 A at the breaker is ~25 A in the motor.
- A B curve trips instantly at 3–5× rating (60–100 A AC, often ~1.4× higher on
  DC). A stall of ~100 A in the motor is only ~80 A at the breaker, so it may
  take the slower thermal trip (seconds) instead of the instant one
  **(unconfirmed)**. Check this once the stall current is known.
- Motors normally need a C curve for starting inrush. The 3 s soft start
  removes that inrush. The bulk caps still draw a short spike at switch-on, so
  watch for nuisance trips.
- 20 A also sits under the rough ~30 A planning figure for the board
  ([model history](recon/evolve-model-history.md)).

**Wiring:**
- Follow the breaker's polarity and line/load markings, and its wiring diagram
  for how to use the two poles.
- The cable from the battery to the breaker is **unprotected**. Keep it as short
  as possible and well insulated.
- Wiring must be rated ≥ 20 A (2.5 mm² for short runs).
- Check that its DC breaking capacity (kA, on the label) is above the pack's
  short-circuit current **(unconfirmed)**.

**After a trip:** find the cause and wait for the blade to stop completely
before resetting. A spinning motor can feed the bus and keep the Nano running,
so an early reset could skip the soft start. **Resetting starts the blade**,
because there is no enable input.

**To do:** measure the real running current with a clamp meter while mowing,
and the stall current from the winding resistance (bench supply at 2 A constant
current, locked rotor, I_stall ≈ 40 V ÷ (R + ~0.05 Ω)).

### Board voltage margins on 12S (50.4 V max)

| Part | Rating | Margin at 50.4 V | Status |
|---|---|---|---|
| Nichicon bulk caps | 63 V | 80 % of rating | OK |
| LM2596HVS-12 | 60 V max in | 10 V | OK |
| IR2101 high side | 600 V offset | large | OK |
| **MOSFETs** | **unknown** | likely 60 V-class (inferred from the 10S design + the 63 V/60 V parts) | **must confirm before running on 12S** |

The ESC was most likely designed for Evolve's 10S (42 V) packs. On 60 V parts,
50.4 V plus switching overshoot is workable but tight. On 40 V parts it would
fail. Ways to confirm without dismounting:
1. a macro photo of any MOSFET marking visible at the paste edge
2. a **current-limited blocking test**: all gates held low, bench supply across one
   high side (VBUS → phase pad), limit ≈ 1 mA, step up to ≈ 55 V. No
   conduction means V(BR)DSS > 55 V. Non-destructive at 1 mA. Needs a > 50 V supply.

**Fit:** ideal for a blade motor (one direction). The 3 + 3 H-bridge is
needed only if the motor must reverse (a drive motor).

## Option B-low: low-side drive (not used for the MVP; use it if current sensing is added)

> Briefly chosen on 2026-12-20, then reverted the same day. With no current sensing
> in the MVP, option B is safer to handle: both motor leads sit at battery − when off.

Same 6 paralleled half-bridges as option B, but the motor is flipped:

```
 battery + ──(+ M −)── U V W A B C (all tied)
```

| State | All LIN | All HIN | Result |
|---|---|---|---|
| Drive | PWM, duty = speed (75 % MVP) | complement of LIN, with dead time | motor sees duty × VBUS |
| Coast / idle | low | low | all off. The motor's − terminal floats up to battery +, so the motor sees 0 V |
| Brake | low | high | motor shorted through the high sides (not used in the MVP) |

**Why (Kurt, 2026-12-20): the board's shunts are low-side**, from the bridge
return to GND.
- With the motor's − terminal on the phases, the **drive** current flows through
  the low-side MOSFETs and the shunts. The sense voltage is **positive** and
  readable by an MCU ADC once it is amplified.
- In option B, the shunts saw only the freewheel current, which was negative.

**Also gained:**
- **The bootstrap problem flips in our favour.** The bootstrap caps recharge
  on every drive (LIN) pulse. The high side only carries the freewheel current,
  which is short at 75 % drive.
- **Mode 0 of the firmware (LIN only) already runs this topology**,
  non-synchronously: the freewheel current goes through the high-side body diodes.

**Watch:**
- **Motor + is permanently at battery +.** The fuse and the e-stop/contactor go
  in battery + **upstream of the motor** as well as the board.
- Treat both motor leads as live whenever the pack is connected.
- **A shorted low-side MOSFET runs the motor flat out.** That is the same failure
  class as a shorted high side in option B, with the same mitigation (fuse +
  contactor).
- **Firmware:** duty applies to LIN, and HIN is the complement. See
  [firmware/nano-mvp](../firmware/nano-mvp/).

## Optional: phase-voltage feedback (2×3 sockets)

The 2×3 sockets appear to carry phase-wire voltage feedback (GND row + 3
signals per motor). A brushed motor doesn't need it, so leave it out of
the first build. Two cheap uses later if wanted:

- **Speed estimate without an encoder:** while coasting (all MOSFETs off),
  the voltage across the motor terminals is back-EMF, which is proportional to speed.
- **Power-up self-test:** with the bus current-limited, pulse each leg and check
  that the phase voltage follows. This catches a shorted or open MOSFET before
  the motor ever runs.

Check the divider ratio first. If the dividers were on the controller board,
the sockets may carry the **raw phase voltage** (up to the bus voltage), so the
MCU input would need its own divider.

## Control options

1. ~~**Keep the original controller board and write our own firmware**~~:
   **rejected 2026-12-20**. Kurt reports the controller board is dead. It stays
   useful as a **reference only**: trace it unpowered to see how the original
   design wired the gate headers, `J1DM` and the LM358 shunt amplifiers.
2. **Plug our MCU in where the controller board went** (**chosen**): drive the gate-driver
   inputs through **J1D and J2D** (HIN + LIN per phase). Take 12 V from `J3D`.
   The 2×3 sockets (phase-voltage sense?) can likely be ignored.
   This needs the header pin map ([nets-and-testpoints.md](recon/nets-and-testpoints.md)).
   With 12 V there, a dev board can be powered through its own regulator.
3. **Use only the MOSFETs**: bypass the on-board gate drive with our own
   driver. Last resort, most rework.

## Decision log

| Date | Decision | Evidence | Notebook entry |
|---|---|---|---|
| 2026-12-27 | **Move the Deta 6665-20B to the battery lead and drop the separate fuse** | One breaker in the battery lead covers controller faults as well as the motor, and works as the power switch | [protection](#protection-dc-breaker-in-the-battery-lead-kurt-2026-12-27) |
| 2026-12-22 | (Position changed 2026-12-27, see above) **Deta 6665-20B (20 A, 2-pole, DC-rated) breaker in the motor lead**, plus the battery-side fuse kept. Replaces an AC-only Deta MCB | An AC breaker may not interrupt a 50 V DC arc. The B curve trips instantly on a jammed blade; the soft start removes the inrush that would otherwise need a C curve | [protection](#protection-dc-breaker-in-the-battery-lead-kurt-2026-12-27) |
| 2026-12-20 | **MVP wiring back to option B** (high-side drive: motor + to phases, motor − to battery −). **No enable input** (Kurt): the motor soft-starts at power-up, and on/off is done by switching the power. No watchdog, because the old Nano bootloader gets stuck in a reset loop after a watchdog reset | No current sensing in the MVP, so the low-side shunt gives no reason to flip the motor. With option B the motor leads are at battery − when off | Kurt |
| 2026-12-20 | ~~**MVP wiring = option B-low**~~ (reverted, see above) (low-side drive): motor + to battery +, motor − to the 6 paralleled phases. The controller switches the motor on by pulling low (LIN = drive, 75 %). Arduino Nano drives the headers | The shunts are low-side (Kurt), so only low-side drive puts the motor current through them as a positive signal. Bootstrap recharges on every drive pulse | Kurt |
| 2026-12-20 | **MVP = fixed 75 % duty**, soft start, on/off. No voltage compensation. LVC by a plug-in cell alarm | Keep the first build simple. 75 % never exceeds 37.8 V on a full 12S pack | Kurt |
| 2026-12-20 | (Later) Run the Ryobi 36 V motor from a 12S LiPo with voltage-compensated duty (≤ 42 V effective), LVC at 42 V bus | The motor is proven on 10S. 12S is the pack on hand. Kurt doesn't want to over-volt the motor | Kurt |
| 2026-12-20 | **Don't dismount the MOSFETs** (under thermal paste on the heatsink). Characterise them in-circuit instead: measure Rds(on) from the voltage drop at a known current, and find the thermal limits by staged load tests with a heatsink temperature probe | Disassembly risks the thermal interface for little gain. The 63 V caps and 60 V LM2596HVS suggest ≥ 60 V parts | Kurt |
| 2026-12-20 | Drive the power board from our own MCU via J1D/J2D (gate drive, HIN + LIN per phase). The original controller is reference only | Kurt: the controller board is dead | [controller survey](../lab-notebook/2026-12-20-controller-board-survey.md) |
| 2026-12-20 | Plan around paralleling all 6 half-bridges (3 + 3 H-bridge), not 2 of 6 | Board has 2 × 3 half-bridges on a shared heatsink. Using 2 of 6 would overload them while 4 idle | [top-side survey](../lab-notebook/2026-12-20-top-side-photo-survey.md) |
