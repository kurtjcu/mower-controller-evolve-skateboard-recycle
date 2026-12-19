# Photos

Committed photos are **resized and metadata-stripped**. Phone photos carry
GPS location and device details in EXIF, and this is a public repo.

## Workflow

1. Drop originals into `photos/_raw/` (git-ignored; keep the originals backed up
   elsewhere).
2. Run the resize script, which writes ~2000 px JPEGs without EXIF into `photos/`:

   ```
   uv run scripts/resize_photos.py photos/_raw photos
   ```

   The script re-encodes every photo, so Pixel "Motion Photo" files (`*.MP.jpg`)
   come out as plain still JPEGs, with the embedded video dropped.

3. Rename to the convention below and reference the photo from a notebook entry.

## Naming

`YYYY-MM-DD_<board-side>_<subject>[_<n>].jpg`

- board-side: `top`, `bottom`, `edge`, `bench`
- subject: what the photo is for, e.g. `overview`, `gate-driver`, `mosfets-phaseA`, `mcu-marking`

Examples: `2026-12-20_top_overview.jpg`, `2026-12-21_bottom_shunts_2.jpg`

## Tips

- Shoot both sides square-on with even light for overviews (useful for tracing
  traces later). Add macro shots for markings.
- Put a ruler or a coin in one overview shot for scale.
