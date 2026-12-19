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
| Board model / silkscreen | TBD |
| Revision / date code | TBD |
| Came from (board model, year) | TBD |
| Condition on arrival | TBD (working? fault history?) |
| Photos | [photos/](../../photos/) |

## Functional blocks

Fill in as each block is identified. Link to photos and notebook entries.

### Power input
- Battery connector: TBD
- Bus voltage range (from pack spec): TBD
- Bulk capacitance: TBD
- Reverse-polarity / anti-spark protection: TBD

### Power stage (the part we want)
- Topology: 3-phase bridge? one per motor (2 motors → 6 half-bridges?) TBD
- MOSFETs: part number, count, package — TBD
- Phase output connectors: TBD

### Gate drive
- Gate driver IC(s): TBD
- Interface: 6× independent PWM / 3× PWM + enable / SPI-configured? TBD
- Logic level of inputs: TBD
- Gate-driver supply (bootstrap? charge pump?): TBD
- Built-in dead-time / shoot-through protection: TBD

### Current / voltage sensing
- Shunts (value, low-side or inline phase): TBD
- Current-sense amplifiers: TBD
- Bus voltage divider: TBD

### Logic and control
- Original MCU: TBD
- Debug header (SWD/JTAG pads?): TBD
- Logic regulators (rails present): TBD
- Remote / radio module: TBD
- Other I/O (lights, buttons, UART): TBD

## Open questions

- [ ] Can we drive the gate driver's inputs directly, cutting or isolating the original MCU?
- [ ] Is the gate-driver supply produced on-board from the bus, or does it rely on the MCU enabling it?
- [ ] What current can the bridge actually handle continuously (thermal path)?
