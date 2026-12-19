# Board recon — overview

The living summary of what we know about the board. Every claim here
should point to evidence: a photo, a notebook entry, or a datasheet. Mark
anything unverified as **(unconfirmed)**.

Detailed records:

- [components.md](components.md) — every identified part
- [nets-and-testpoints.md](nets-and-testpoints.md) — traced connections and test points

## Identification

| | |
|---|---|
| Board model / silkscreen | "Dual Motor Driver Board For Evolve Skateboards — By A.M." ([notebook](../../lab-notebook/2026-12-20-top-side-photo-survey.md)) |
| Revision / date code | `20160404` on the silkscreen (probably 2016-04-04) |
| Came from (board model, year) | TBD |
| Condition on arrival | TBD (working? fault history?) |
| Photos | [top overview](../../photos/2026-12-20_top_overview.jpg) |

**Summary so far:** a dual-motor **power board** with 2 × 3 half-bridges. The
gate drivers, bulk caps and a buck supply are on top, and the MOSFETs are on the
underside, on the heatsink. There's no MCU, so control came from a separate board
that plugged into the female headers (unconfirmed).

## Functional blocks

### Power input
- Battery connector: red and black leads soldered at the top right
- Bus voltage range: TBD. The 63 V bulk caps suggest a pack of 50 V or less (unconfirmed)
- Bulk capacitance: 2× Nichicon 470 µF 63 V, plus 2× electrolytics of unknown value
- Reverse-polarity / anti-spark protection: none seen on top

### Power stage (the part we want)
- Topology: **two 3-phase bridges**. The phase pads are U/V/W (motor 1) and A/B/C (motor 2)
- MOSFETs: on the **underside, mounted to the heatsink** (observed). Part number and count TBD
- Phase outputs: wires soldered directly to the pads labelled U, V, W, A, B, C

### Gate drive
- Gate driver IC(s): 6× SOIC-8, marking read as **IR2101S** (likely), one per half-bridge
- Bootstrap diodes: RS1M (SMA), one per driver (`D1x`)
- Interface: IR2101 has independent HIN/LIN inputs (from memory; check the datasheet)
- Logic level of inputs: TBD. The IR2101 threshold is about 3 V, so 3.3 V may be marginal (unconfirmed)
- Gate-driver supply: probably ~12 V from the U1D buck (unconfirmed)
- Built-in dead-time / shoot-through protection: **none in the IR2101**, so the MCU must provide it (unconfirmed)

### Current / voltage sensing
- Shunts: two thick-wire loops at the top, one labelled R2D. These are likely wire current shunts (unconfirmed)
- Current-sense amplifiers: none identified on top
- Bus voltage divider: TBD

### Logic and control
- Original MCU: **not on this board**. It was on a separate controller board that plugged into the three 2×4 headers and handled the hall sensors directly (Kurt)
- This board is **"dumb"**: gate drivers and current measurement only (Kurt)
- Connectors: female headers. `J3D` 2×4 at top centre and two 2×4 in the middle (with `103` resistor networks between them) took the controller board. Two 2×3 headers sit in the bottom corners, one per motor, probably current-sense outputs (unconfirmed)
- Logic supply: U1D, a TO-263-5 buck regulator, with a 68 µH inductor and a 150 µF/16 V tantalum `C100`. Output voltage TBD; probably ~12 V for the drivers
- Remote / radio module: not on this board

## Open questions

- [ ] What is on each header pin? (Most important. This decides how our MCU connects.)
- [ ] MOSFET part number, count per half-bridge, and the thermal path
- [ ] U1D output voltage, and whether it starts on bus power alone or needs an enable from the logic board
- [ ] Shunt values, and where their sense lines go. Do they reach the 2×3 headers? Is there an amplifier, or are they raw shunt voltage?
- [ ] Is the original logic board still around?
