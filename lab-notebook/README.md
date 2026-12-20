# Lab notebook

One file per session, named `YYYY-MM-DD-short-slug.md` (add `-2` etc. for a
second session on the same day). Copy [TEMPLATE.md](TEMPLATE.md) to start.

Rules:

- **Write before you power up.** Record the question and expected result first.
- **Record failures and surprises.** A dead end is a finding.
- **Never edit an old entry's results.** If later work shows it was wrong, add
  a dated correction note at the bottom and link the new entry.
- Promote confirmed facts into [docs/recon/](../docs/recon/) and link back here.

## Index

| Date | Entry | Summary |
|---|---|---|
| 2026-12-20 | [Top-side photo survey](2026-12-20-top-side-photo-survey.md) | Dual-motor power board (2×3 phases). IR2101S drivers, buck supply, no MCU on board, so control comes via the female headers |
| 2026-12-20 | [Controller board survey](2026-12-20-controller-board-survey.md) | ST LQFP-48 MCU with an SWD header. 2×3 headers (U V W / C B A), first read as gate drive (later revised, see below). `J3DM` = +12 V. `J2DM` reworked with magnet wire |
| 2026-12-20 | [Gate socket ground pins](2026-12-20-gate-socket-ground-pins.md) | On each 2×3 the edge row is GND, with 3 signals. **Update:** the gate drive is on J1D/J2D (2 signals per phase, so IR2101). The 2×3s are probably phase-voltage sense. J3D = DC-DC |
| 2026-12-20 | [Detail photo assessment](2026-12-20-detail-photo-assessment.md) | 7 close-ups. **IR2101S confirmed. U1D = LM2596HVS-12. Inductor 33 µH (not 68).** Corrosion on U1D, rework residue on J2D |
| 2026-12-20 | [First power-up (plan)](2026-12-20-first-power-up-plan.md) | Step 1: 20 V bench supply at 0.1–0.2 A. Step 2: 42 V via a 100 Ω limiter. No MCU or motor. Expected values and stop conditions |
