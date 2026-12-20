# Component inventory

One row per distinct part (group identical parts with a count). `Ref` is the
silkscreen designator if present, otherwise our own label (e.g. `Q?-A`).

**Confidence:** `confirmed` (datasheet matches marking + package + pinout
checked), `likely` (marking lookup only), `guess`.

| Ref | Qty | Marking (verbatim) | Package | Identified as | Function | Datasheet | Confidence | Photo / notebook |
|---|---|---|---|---|---|---|---|---|
| U1x (x = U,V,W,A,B,C) | 6 | `IR2101S` / `634P` / IR logo / `H 7N7A` | SOIC-8 | **IR2101S** | High/low-side gate driver, one per half-bridge. HIN + LIN, no internal dead-time | [IR2101S](https://www.infineon.com/api/redirect/ispn/IR2101S) | confirmed (marking, [detail photos](../../lab-notebook/2026-12-20-detail-photo-assessment.md)) |
| R3x, R5x, R7x, R9x | 24 (4 per phase) | `1000` (R5C is blurred) | 1206 | 100 Ω | Gate resistors, one per MOSFET? **No turn-off diode across them**, so the gate discharges through 100 Ω only. That sets the dead-time margin (see [mcu-selection](../mcu-selection.md)) | | likely (phase C photo, 2026-12-20) | [B-C corner](../../photos/2026-12-20_top_phase-B-C-corner.jpg) |
| R4x, R6x, R8x, R10x | 24 (4 per phase) | `473` | 0805 | 47 kΩ | Gate-source pull-downs, one per MOSFET? | | likely | [B-C corner](../../photos/2026-12-20_top_phase-B-C-corner.jpg) |
| (MOSFETs, underside) | 24? | not visible | ? | ? | 4 gate resistors per phase suggests **2 MOSFETs in parallel per switch** (4 per half-bridge) **(unconfirmed)** | | inferred from layout | — |
| R11x | 6 | `1003` | 1206 | 100 kΩ | Beside the phase pad and D2x. Top of the phase-feedback divider? | | guess | [top](../../photos/2026-12-20_top_overview.jpg), [nb](../../lab-notebook/2026-12-20-top-side-photo-survey.md) |
| D1x | 6 | `RS1M` | SMA | RS1M 1 A 1000 V fast-recovery diode | Bootstrap diode for the driver | TBD | likely | top, nb |
| D2x | 6 | `YV` + small logo | SMA | ? | Next to each phase pad (TVS/clamp?) | | guess | detail photos |
| C3D, C4D (area) | 2 | `nichicon 470µF 63V` | Radial electrolytic | Nichicon 470 µF 63 V | DC bus bulk | | confirmed (marking) | top |
| C5D, C6D (area) | 2 | `85°C`, `B1218` / `B1330` (brand not legible) | Radial electrolytic | ? | DC bus bulk | | guess | top |
| R2D + 1 more | 2 | none (bent wire) | Wire loop | Wire shunt? | Current sensing? | | guess | top |
| U1D | 1 | NS logo, `YTM41RRP`, `LM2596HVS`, `-12`, `P+` | TO-263-5 | **LM2596HVS-12** (60 V max input, fixed 12 V) | **12 V** rail from the bus, for the drivers. **Corrosion on the middle lead**, inspect it | | confirmed (marking) | detail photos |
| L (centre) | 1 | `330` (earlier misread upside down as `680`) | Shielded SMD power inductor | 33 µH | Buck inductor for U1D | | likely | detail photos |
| C100 | 1 | `157C` / `30161` | Tantalum, case D? | 150 µF 16 V (AVX code) | Buck output cap | | likely | top |
| J3D | 1 | — | 2×4 female 2.54 mm | Header | DC-DC converter output: +12 V / GND | | observed (Kurt) | top |
| J1D, J2D (centre) | 2 | — | 2×4 female 2.54 mm | Header | **Gate drive**, one motor each: HIN + LIN per phase (6) + 2 TBD | | observed (Kurt) | top, [nb](../../lab-notebook/2026-12-20-gate-socket-ground-pins.md) |
| J4D (bottom right) + 1 (bottom left) | 2 | — | 2×3 female 2.54 mm | Header | Edge row GND + 3 signals. Phase-voltage feedback. Unused for us | | likely | top, [nb](../../lab-notebook/2026-12-20-gate-socket-ground-pins.md) |
| RN1–RN4 | 4 | `103` | SMD resistor array | 10 kΩ ×4 network (16 resistors) | Between J1D and J2D, on the header signal lines. **Very likely pull-downs** on the driver inputs: not series (header-to-driver beeps), and not pull-ups on both inputs of a phase (only 5 mA idle at 20 V, no shoot-through). One 10 kΩ reading, input pin → GND, would confirm | | likely (inferred) | top, [power-up](../../lab-notebook/2026-12-20-first-power-up-plan.md) |
| Q? (underside) | ? | not read | ? | Power MOSFETs | Half-bridge switches, mounted to the heatsink | | observed (Kurt) | — |

## Controller board

Photo: [connector side](../../photos/2026-12-20_controller_connector-side.jpg).
Notebook: [controller survey](../../lab-notebook/2026-12-20-controller-board-survey.md).

| Ref | Qty | Marking (verbatim) | Package | Identified as | Function | Datasheet | Confidence |
|---|---|---|---|---|---|---|---|
| U1 | 1 | ST logo; rest hidden under magnet wire | LQFP-48 | STM32? | Main MCU | | guess |
| Y1 | 1 | not read | 4-pad SMD crystal | Crystal | MCU clock | | likely |
| SWD | 1 | silkscreen `SWD` | 3-pin 2.54 mm TH | Debug header | SWDIO / SWCLK / GND? | | likely |
| U5 | 1 | ST logo, rest not legible | DPAK | Linear regulator | 12 V → 5 V? | | guess |
| U6 | 1 | `AMS1117` | SOT-223 | AMS1117 LDO | → 3.3 V? | | likely (marking) |
| C24 | 1 | `157C` | Tantalum | 150 µF 16 V | Regulator input/output bulk | | likely |
| U3 | 1 | `LM358` (TI logo) | SOIC-8 | LM358 dual op-amp | Shunt amplifier? | | likely (marking) |
| U4 | 1 | not legible | SOIC-14 | ? (quad comparator / op-amp?) | ? | | guess |
| U9 | 1 | not read | SOIC-8 | ? | Next to the `PSEN` pads and trimpot `R15`. Pack/power sense? | | guess |
| U2 | 1 | `ATMLH6?? 16CM` | SOIC-8 | AT24C16-class EEPROM | Settings storage | | likely |
| U10 | 1 | not read | SOT-23 | ? | Near the top-left 5-pin connector, `L6`, `D2` | | guess |
| D2 | 1 | `M7` | SMA | 1N4007-class rectifier | Protection on the top-left connector? | | likely |
| RN1, RN4 | 2 | `101` | 4-resistor array | 100 Ω | Hall input series resistors | | likely |
| RN2, RN5 | 2 | `103` | 4-resistor array | 10 kΩ | Hall input pull-ups | | likely |
| J5DM | 1 | silkscreen `U V W` | 2×3 male 2.54 mm | Header | Phase-voltage sense via resistor dividers? (motor 1) | | guess |
| J?DM (top right) | 1 | silkscreen `C B A` | 2×3 male 2.54 mm | Header | Phase-voltage sense? (motor 2) | | guess |
| J3DM | 1 | silkscreen `+12V`, `GND` | 2×4 male SMD | Header | 12 V in from the power board | | likely |
| J1DM | 1 | — | 2×4 male SMD | Header | Gate drive out, one motor | | likely (Kurt's trace of J1D) |
| J2DM | 1 | — | 2×4 SMD footprint, **header removed** | — | Pads reworked with magnet wire | | observed |
| Radio | 1 | `YJ-1303S`? | Daughter module | 2.4 GHz receiver? | Remote link | | guess |
| Left 5-pin ×3 | 3 | — | ~2.5 mm white wire-to-board | Connectors | 2× hall inputs (motor 1/2), 1× unknown | | likely (halls) |
| UART | 1 | silkscreen `UART` | 4-pin white | Connector | Serial | | likely |
| RLYCON | 1 | silkscreen `RLYCON` | 3-pin white | Connector | Relay control | | likely |

## Marking lookup tips

- Read markings under angled light or with a phone macro photo; record them
  **verbatim**, including date codes, before interpreting them.
- SMD code lookups: search the marking + package (e.g. "SOT-23 marking XX").
- MOSFETs: record Vds, Rds(on), Qg from the datasheet — they set gate-drive and
  thermal limits for the mower.
