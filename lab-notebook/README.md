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
| 2026-12-20 | [Controller board survey](2026-12-20-controller-board-survey.md) | ST LQFP-48 MCU with an SWD header. Gate drive on the 2×3 headers (U V W / C B A). `J3DM` = +12 V. `J2DM` reworked with magnet wire |
