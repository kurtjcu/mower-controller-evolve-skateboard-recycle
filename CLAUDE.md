# CLAUDE.md — project notes

## This repo is PUBLIC

- Never commit personal details: no addresses, no email addresses, no serial
  numbers of the owner's own gear, no location data.
- Photos go in only through `scripts/resize_photos.py`, which strips EXIF/GPS.
  Never commit a file from `photos/_raw/`.
- Never commit datasheet PDFs (link them in `datasheets/README.md`) or any
  dump of Evolve's original firmware.

## Current phase: recon (no GSD yet)

The work right now is documentation and bench testing, not code. GSD is not
in use yet. It may be adopted once firmware work starts.

OpenSpec is installed (`openspec/`, skills in `.agents/skills/` symlinked
from `.claude/skills/`) for spec-driven changes when they are wanted. Recon
findings themselves live in the lab notebook and `docs/recon/`, not in
OpenSpec specs.

The OpenSpec CLI is not installed globally. Wherever a skill says
`openspec <args>`, run `bash scripts/openspec <args>` instead. It runs a pinned
version through npx inside the `dev` distrobox, with telemetry off.

Until then:

- Discoveries go in a dated `lab-notebook/` entry (copy `TEMPLATE.md`).
- Confirmed facts get promoted into `docs/recon/` with a link back to the
  notebook entry.
- Mark anything not verified on the board as **(unconfirmed)**. Never present
  a guess about the board's parts or nets as fact.

## Branching

Git flow is initialised (`main` / `develop`, prefix `feature/`).
- Work happens on `feature/<n>-<name>`, created with `git flow feature start`.
- **Do not run `git flow feature finish`.** It merges into develop locally.
  Changes reach develop via a PR that a human merges.

## Tooling

- Python scripts use PEP 723 inline metadata. Run them with `uv run scripts/<x>.py`
  inside the `dev` distrobox.
- Firmware toolchain: TBD once the MCU is chosen (see `docs/mcu-selection.md`).
