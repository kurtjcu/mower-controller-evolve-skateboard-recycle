# Component inventory

One row per distinct part (group identical parts with a count). `Ref` is the
silkscreen designator if present, otherwise our own label (e.g. `Q?-A`).

**Confidence:** `confirmed` (datasheet matches marking + package + pinout
checked), `likely` (marking lookup only), `guess`.

| Ref | Qty | Marking (verbatim) | Package | Identified as | Function | Datasheet | Confidence | Photo / notebook |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## Marking lookup tips

- Read markings under angled light or with a phone macro photo; record them
  **verbatim**, including date codes, before interpreting them.
- SMD code lookups: search the marking + package (e.g. "SOT-23 marking XX").
- MOSFETs: record Vds, Rds(on), Qg from the datasheet — they set gate-drive and
  thermal limits for the mower.
