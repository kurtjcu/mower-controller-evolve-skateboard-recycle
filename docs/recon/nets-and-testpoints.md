# Nets and test points

Traced connections, written as we go. Measure **unpowered** (continuity/diode
mode) unless the row says otherwise.

## Nets

| Net name (ours) | Connects | Measured how | Notebook entry |
|---|---|---|---|
| GND | | | |
| VBUS | | | |
| | | | |

## Power-board sockets (female)

Source: [gate socket notebook](../../lab-notebook/2026-12-20-gate-socket-ground-pins.md) (Kurt's traces).

| Socket | Pins | Carries | Status |
|---|---|---|---|
| J1D 2×4 | 6 + 2 | **Gate drive, one motor**: HIN + LIN for 3 phases, plus 2 pins TBD | traced (Kurt). Pin order TBD |
| J2D 2×4 | 6 + 2 | **Gate drive, the other motor**: same | traced (Kurt). Pin order TBD |
| J3D 2×4 | 8 | DC-DC converter: +12 V / GND | traced (Kurt) |
| 2×3 bottom left | 3 + 3 | Edge row = GND. Inner row = 3 signals: phase-voltage sense? | GND row measured. Signals TBD |
| 2×3 bottom right | 3 + 3 | Same | as above |

### J1D / J2D pin map (to fill in)

| Socket | Pin | Net (driver + pin) | Phase | Measured how |
|---|---|---|---|---|
| J1D | 1–8 | | | |
| J2D | 1–8 | | | |

## Gate-driver pin map (IR2101S, likely)

| Driver pin | Function | Connected to | Notes |
|---|---|---|---|
| 1 | VCC | 12 V | |
| 2 | HIN | J1D/J2D pin TBD | high-side input |
| 3 | LIN | J1D/J2D pin TBD | low-side input |
| 4 | COM | GND | |
| 5 | LO | low-side gate | |
| 6 | VS | phase node | |
| 7 | HO | high-side gate | |
| 8 | VB | bootstrap (RS1M + cap) | |

## Test points and voltages (powered)

| Point | Expected | Measured | Supply V / current limit | Date | Notebook entry |
|---|---|---|---|---|---|
| | | | | | |
