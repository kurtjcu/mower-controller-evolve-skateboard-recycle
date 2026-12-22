# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10"]
# ///
"""Resize board photos for committing and strip all metadata (EXIF/GPS).

Usage:
    uv run scripts/resize_photos.py <input_dir> <output_dir> [--max-px 2000] [--quality 85]

Existing files in output_dir are never overwritten.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}


def process(src: Path, dst: Path, max_px: int, quality: int) -> None:
    with Image.open(src) as im:
        # Apply the EXIF orientation to the pixels before the metadata is dropped.
        im = ImageOps.exif_transpose(im)
        im.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
        clean = im.convert("RGB") if im.mode not in ("RGB", "L") else im.copy()
        clean.info.clear()  # drop EXIF, XMP, ICC, comments carried from the source
        clean.save(dst, "JPEG", quality=quality, optimize=True, exif=b"")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("input_dir", type=Path)
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--max-px", type=int, default=2000, help="longest edge in pixels")
    ap.add_argument("--quality", type=int, default=85, help="JPEG quality")
    args = ap.parse_args()

    if not args.input_dir.is_dir():
        print(f"not a directory: {args.input_dir}", file=sys.stderr)
        return 2
    args.output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for src in sorted(args.input_dir.iterdir()):
        if src.suffix.lower() not in EXTENSIONS:
            continue
        dst = args.output_dir / f"{src.stem}.jpg"
        if dst.exists():
            print(f"skip (exists): {dst}")
            continue
        process(src, dst, args.max_px, args.quality)
        kb = dst.stat().st_size // 1024
        print(f"{src.name} -> {dst} ({kb} KB)")
        count += 1

    print(f"done: {count} photo(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
