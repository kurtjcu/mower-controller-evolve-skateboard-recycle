# Board recon — overview

The living summary of what we know about the board. Every claim here
should point to evidence: a photo, a notebook entry, or a datasheet. Mark
anything unverified as **(unconfirmed)**.

Detailed records:

- [components.md](components.md) — every identified part
- [nets-and-testpoints.md](nets-and-testpoints.md) — traced connections and test points

The ESC is a **two-board stack** by the same designer ("A.M."):

| | Power board | Controller board |
|---|---|---|
| Silkscreen | "Dual Motor Driver Board For Evolve Skateboards" | "Dual Motor Controller For Evolve Skateboards" |
| Date code | `20160404` | `20160304` |
| Designator suffix | `D` (e.g. `J3D`) | `DM` (e.g. `J3DM`) |
| Photo | [top overview](../../photos/2026-12-20_top_overview.jpg) | [connector side](../../photos/2026-12-20_controller_connector-side.jpg) |
| Notebook | [top-side survey](../../lab-notebook/2026-12-20-top-side-photo-survey.md) | [controller survey](../../lab-notebook/2026-12-20-controller-board-survey.md) |

Still unknown: which skateboard model it came from, and its condition on arrival.

## Board-to-board connectors

| Power board (female) | Controller (male) | Carries | Evidence |
|---|---|---|---|
| 2×3, bottom left | `J5DM`, silkscreen U V W | **Gate drive, motor 1** (likely 3× HIN + 3× LIN) | silkscreen; Kurt |
| 2×3, bottom right | 2×3, silkscreen C B A | **Gate drive, motor 2** | silkscreen; Kurt |
| `J3D` 2×4 | `J3DM` 2×4 | **+12 V and GND** (plus 4 pins not yet known) | `J3DM` silkscreen |
| 2×4 (centre) | `J1DM` 2×4 | Unknown. Current sense? It's near the LM358 | guess |
| 2×4 (centre) | `J2DM`. **Header removed; pads reworked with magnet wire** | Unknown | photo |

Pin-level mapping goes in [nets-and-testpoints.md](nets-and-testpoints.md).

## Power board

### Power input
- Battery connector: red and black leads soldered at the top right
- Bus voltage range: TBD. The 63 V bulk caps suggest a pack of 50 V or less (unconfirmed)
- Bulk capacitance: 2× Nichicon 470 µF 63 V, plus 2× electrolytics of unknown value
- Reverse-polarity / anti-spark protection: none seen on top

### Power stage (the part we want)
- Topology: **6 half-bridges**, in two 3-phase groups: U/V/W (motor 1) and A/B/C (motor 2)
- MOSFETs: on the **underside, mounted to the heatsink** (observed). Part number and count TBD
- Phase outputs: wires soldered directly to the pads labelled U, V, W, A, B, C

### Gate drive
- 6× SOIC-8, marking read as **IR2101S** (likely), one per half-bridge
- Bootstrap diodes: RS1M (SMA), one per driver (`D1x`)
- Inputs: on the 2×3 headers (see the connector table above)
- Logic level of inputs: TBD. The IR2101 threshold is about 3 V, so 3.3 V may be marginal (unconfirmed)
- Driver supply: **12 V** from the on-board buck `U1D` (confirmed by the `J3DM` silkscreen)
- Dead-time / shoot-through protection: **none in the IR2101**, so the MCU must provide it (unconfirmed)

### Current sensing
- Two thick-wire loops at the top, one labelled R2D. These are likely wire current shunts (unconfirmed)
- Amplification happens on the controller board (LM358) (unconfirmed)

### 12 V supply
- `U1D`: a TO-263-5 buck regulator, with a 68 µH inductor and `C100` (150 µF/16 V tantalum)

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

- [ ] Pin map of each 2×3: which pin is which HIN/LIN? (Decides how our MCU connects.)
- [ ] Pins on `J3D` and the two centre 2×4s. Trace them on the power board, using the dead controller's `J1DM`/`J3DM` as a guide
- [ ] Do the `103` networks on the power board pull the driver inputs low (outputs safe with nothing plugged in)?
- [ ] MOSFET part number, count per half-bridge, and the thermal path
- [ ] Shunt values, and where their sense lines go
