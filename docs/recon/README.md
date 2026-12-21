# Board recon — overview

The living summary of what we know about the board. Every claim here
should point to evidence: a photo, a notebook entry, or a datasheet. Mark
anything unverified as **(unconfirmed)**.

Detailed records:

- [components.md](components.md) — every identified part
- [nets-and-testpoints.md](nets-and-testpoints.md) — traced connections and test points
- [board-diagrams.md](board-diagrams.md) — Mermaid diagrams: layout, signal flow, header pinouts, MVP wiring
- [evolve-model-history.md](evolve-model-history.md) — Evolve models, motor wattages and ESC ratings over time (desk research, unconfirmed)

The ESC is a **two-board stack** by the same designer ("A.M."):

| | Power board | Controller board |
|---|---|---|
| Silkscreen | "Dual Motor Driver Board For Evolve Skateboards" | "Dual Motor Controller For Evolve Skateboards" |
| Date code | `20160404` | `20160304` |
| Designator suffix | `D` (e.g. `J3D`) | `DM` (e.g. `J3DM`) |
| Photo | [top overview](../../photos/2026-12-20_top_overview.jpg) | [connector side](../../photos/2026-12-20_controller_connector-side.jpg) |
| Notebook | [top-side survey](../../lab-notebook/2026-12-20-top-side-photo-survey.md) | [controller survey](../../lab-notebook/2026-12-20-controller-board-survey.md) |

Still unknown: which skateboard model it came from, and its condition on arrival.
Most likely a Bamboo/Carbon GT, probably 10S (unconfirmed, desk research:
[evolve-model-history.md](evolve-model-history.md)).

## Board-to-board connectors

| Power board (female) | Controller (male) | Carries | Evidence |
|---|---|---|---|
| `J1D` 2×4 (centre) | `J1DM` | **Gate drive, one motor**: 2 signals per phase (HIN + LIN ×3) + 2 pins TBD | Kurt's trace |
| `J2D` 2×4 (centre) | `J2DM` (header removed, magnet-wire rework) | **Gate drive, the other motor**: same layout | Kurt's trace |
| `J3D` 2×4 | `J3DM` 2×4 | **DC-DC converter: +12 V and GND** | Kurt's trace; `J3DM` silkscreen |
| 2×3, bottom left | `J5DM`, silkscreen U V W | Edge row = 3× GND, inner row = 3 signals. **Phase-wire voltage feedback** (Kurt's inspection). Not needed for a brushed motor; optional uses in [design-notes](../design-notes.md#optional-phase-voltage-feedback-2-sockets) | Kurt's continuity check and inspection; resistor dividers on the controller |
| 2×3, bottom right | 2×3, silkscreen C B A | Same as above, for the A/B/C motor | as above |

Pin-level mapping goes in [nets-and-testpoints.md](nets-and-testpoints.md).

## Power board

### Power input
- Battery connector: red and black leads soldered at the top right
- Bus voltage range: TBD. The 63 V bulk caps suggest a pack of 50 V or less (unconfirmed)
- Bulk capacitance: 2× Nichicon 470 µF 63 V, plus 2× electrolytics of unknown value
- Reverse-polarity / anti-spark protection: none seen on top

### Power stage (the part we want)
- Topology: **6 half-bridges**, in two 3-phase groups: U/V/W (motor 1) and A/B/C (motor 2)
- MOSFETs: on the **underside, mounted to the heatsink** under thermal paste (observed). **Not being dismounted** ([decision](../design-notes.md#decision-log)). Rds(on) and thermal limits will be measured in-circuit. Vds is likely ≥ 60 V (inference from the 63 V caps and the 60 V LM2596HVS)
- Phase outputs: wires soldered directly to the pads labelled U, V, W, A, B, C

### Gate drive
- 6× **IR2101S**, **confirmed** from the marking `IR2101S / 634P` ([detail photos](../../lab-notebook/2026-12-20-detail-photo-assessment.md)), one per half-bridge
- **Two inputs per phase** (HIN + LIN) on J1D/J2D ([notebook](../../lab-notebook/2026-12-20-gate-socket-ground-pins.md))
- Bootstrap diodes: RS1M (SMA), one per driver (`D1x`)
- Logic level: **V_IH ≥ 3.0 V, V_IL ≤ 0.8 V** (IR PD60043). 5 V logic is comfortable. 3.3 V is marginal, so use a 5 V HCT buffer
- **Internal pull-downs on HIN/LIN** (datasheet block diagram). Unconnected inputs mean that half-bridge is off
- Driver supply: **12 V** from the on-board buck `U1D`, via J3D
- Dead-time: **none in the IR2101**, so the MCU must provide it (general knowledge; confirm on the datasheet)

### Current sensing
- Two thick-wire loops at the top, one labelled R2D. These are likely wire current shunts (unconfirmed)
- Amplification happens on the controller board (LM358) (unconfirmed)

### 12 V supply
- `U1D`: **LM2596HVS-12** (confirmed marking). Fixed 12 V out, **60 V max in**. Needs the bus at about ≥ 14–15 V to regulate. 33 µH inductor, `C100` 150 µF tantalum
- **Green corrosion on U1D's middle lead.** Inspect and clean it before power-up

The power board is **"dumb"**: gate drivers, shunts and the 12 V buck only (Kurt).

## Controller board (dead; reference only)

Kurt reports this board is **dead**. We won't use its MCU. Keep it as a map:
an unpowered continuity trace shows how the original design used each header pin.

- MCU `U1`: an LQFP-48 with an **ST logo**, probably an STM32 (part number hidden under magnet wires). Crystal `Y1`
- Debug: 3-pin **SWD** header at the right edge
- Supply: 12 V in on `J3DM`. Then `U5` (an ST DPAK regulator, likely 5 V) and `U6` **AMS1117** (likely 3.3 V)
- Current sense: `U3` **LM358** dual op-amp, and `U4` SOIC-14 (unread)
- `U9` + trimpot `R15` + a `PSEN` connection: power/pack sensing? (unconfirmed)
- EEPROM: `U2`, Atmel AT24C16-class (likely)
- Hall inputs: two 5-pin connectors on the left, with 100 Ω series and 10 kΩ pull-up networks
- Other I/O:
  - a third 5-pin connector on the left (power/switch?)
  - `UART`, 4-pin
  - `RLYCON`, 3-pin
  - an `RL1` footprint
  - `DAC`, 3-pin
- Radio: a `YJ-1303S`-type daughter module (the remote receiver)
- **Rework**: the `J2DM` header has been removed, and magnet wires run to the MCU and the radio

## Open questions

- [ ] J1D / J2D pin map: which pin is HIN/LIN for each phase, and what the other 2 pins are
- [ ] Which motor is on J1D and which is on J2D
- [ ] Confirm the 2×3s are phase-voltage sense (inner pins go to the phase nodes through resistors?)
- [ ] Remaining pins on `J3D` (besides 12 V and GND)
- [x] `103` networks between J1D and J2D: **very likely pull-downs** (inferred from the 5 mA idle current and the continuity results. Confirm with one 10 kΩ input → GND reading). Inputs are also held low by the IR2101's internal pull-downs
- [ ] MOSFET Rds(on) per half-bridge (in-circuit: known current, measure the drop) and the thermal limit (staged load test)
- [ ] Shunt values, and where their sense lines go
