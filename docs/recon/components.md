# Component inventory

One row per distinct part (group identical parts with a count). `Ref` is the
silkscreen designator if present, otherwise our own label (e.g. `Q?-A`).

**Confidence:** `confirmed` (datasheet matches marking + package + pinout
checked), `likely` (marking lookup only), `guess`.

| Ref | Qty | Marking (verbatim) | Package | Identified as | Function | Datasheet | Confidence | Photo / notebook |
|---|---|---|---|---|---|---|---|---|
| U1x (x = U,V,W,A,B,C) | 6 | `IR2101S` + date/lot lines (partly legible) | SOIC-8 | IR2101S | High/low-side gate driver, one per half-bridge | TBD | likely | [top](../../photos/2026-12-20_top_overview.jpg), [nb](../../lab-notebook/2026-12-20-top-side-photo-survey.md) |
| D1x | 6 | `RS1M` | SMA | RS1M 1 A 1000 V fast-recovery diode | Bootstrap diode for the driver | TBD | likely | top, nb |
| D2x | 6 | not read | SMA | ? | Next to each phase pad (TVS/clamp?) | | guess | top |
| C3D, C4D (area) | 2 | `nichicon 470µF 63V` | Radial electrolytic | Nichicon 470 µF 63 V | DC bus bulk | | confirmed (marking) | top |
| C5D, C6D (area) | 2 | `85°C`, `B1218` / `B1330` (brand not legible) | Radial electrolytic | ? | DC bus bulk | | guess | top |
| R2D + 1 more | 2 | none (bent wire) | Wire loop | Wire shunt? | Current sensing? | | guess | top |
| U1D | 1 | not visible | TO-263-5 | Buck regulator (LM2596/LM2576-class?) | Low-voltage rail from the bus, probably ~12 V for the drivers | | guess | top |
| L (centre) | 1 | `680` | Shielded SMD power inductor | 68 µH | Buck inductor for U1D | | likely | top |
| C100 | 1 | `157C` / `30161` | Tantalum, case D? | 150 µF 16 V (AVX code) | Buck output cap | | likely | top |
| J3D | 1 | — | 2×4 female 2.54 mm | Header | Controller board connection | | observed (Kurt) | top |
| J? (centre) | 2 | — | 2×4 female 2.54 mm | Header | Controller board connection | | observed (Kurt) | top |
| J? (bottom corners) | 2 | — | 2×3 female 2.54 mm | Header | One per motor. Current-sense output? (board carries no hall signals, per Kurt) | | guess | top |
| RN? | 4 | `103` | SMD resistor array | 10 kΩ network | Between the centre headers; pull-downs on driver inputs? | | guess | top |
| Q? (underside) | ? | not read | ? | Power MOSFETs | Half-bridge switches, mounted to the heatsink | | observed (Kurt) | — |

## Marking lookup tips

- Read markings under angled light or with a phone macro photo; record them
  **verbatim**, including date codes, before interpreting them.
- SMD code lookups: search the marking + package (e.g. "SOT-23 marking XX").
- MOSFETs: record Vds, Rds(on), Qg from the datasheet — they set gate-drive and
  thermal limits for the mower.
