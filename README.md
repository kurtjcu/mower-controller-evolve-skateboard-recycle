# mower-controller-evolve-skateboard-recycle

Reusing the power stage of a retired **Evolve Skateboards BLDC controller (ESC)**
to drive the **brushed DC motor of a ride-on/push mower**, under a new
microcontroller.

A 3-phase BLDC inverter is three half-bridges. A brushed DC motor needs only
two of them (an H-bridge for forward/reverse and braking), or just one if it
runs in one direction only. Everything else on the board — gate drivers, current
shunts, bulk capacitance, the battery connector — is potentially reusable.

> **Status: recon.** No firmware yet. We are documenting the board and
> testing it before deciding how to drive it.

## Safety first

This project involves lithium battery packs, high-current MOSFET bridges and
bulk capacitors that hold charge after power-off. Read [docs/SAFETY.md](docs/SAFETY.md)
before powering anything.

## Repository layout

| Path | What lives there |
|---|---|
| [docs/recon/](docs/recon/) | What the board *is*: overview, component inventory, nets and test points |
| [docs/design-notes.md](docs/design-notes.md) | How a BLDC bridge becomes a brushed-motor driver — options and trade-offs |
| [docs/mcu-selection.md](docs/mcu-selection.md) | Requirements and candidates for the replacement controller |
| [docs/SAFETY.md](docs/SAFETY.md) | Bench rules for working on the board |
| [lab-notebook/](lab-notebook/) | Dated record of every test and discovery, including the failures |
| [photos/](photos/) | Board photos (resized, metadata stripped) |
| [captures/](captures/) | Scope / logic analyser captures referenced from the notebook |
| [datasheets/](datasheets/) | Links to datasheets for identified parts |
| [scripts/](scripts/) | Helper scripts (e.g. photo resizing) |

## Process

1. **Identify** — photograph both sides, read every part marking, fill in
   [docs/recon/components.md](docs/recon/components.md).
2. **Trace** — map power, gate-drive and MCU nets with a meter; record in
   [docs/recon/nets-and-testpoints.md](docs/recon/nets-and-testpoints.md).
3. **Test** — current-limited bench supply only, one question per session, logged
   in the [lab notebook](lab-notebook/).
4. **Decide** — pick the drive approach and MCU from evidence, not guesses.
5. **Build** — firmware and wiring for the mower.

## Target (to be filled in)

| | Skateboard ESC (source) | Mower (target) |
|---|---|---|
| Battery | TBD | TBD |
| Motor | 2× BLDC hub/belt motors | Brushed DC, TBD |
| Continuous current | TBD | TBD |
| Control input | Wireless remote | TBD (throttle pot? switch?) |

## Licence

- Code (`scripts/`, future `firmware/`): [MIT](LICENSE)
- Documentation, photos and captures: [CC BY 4.0](LICENSE-docs)

Evolve Skateboards is a trademark of its owner. This project is not affiliated
with or endorsed by Evolve. Their firmware is not reproduced here.
