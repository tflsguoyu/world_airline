#!/usr/bin/env python3
"""Generate lightweight WebP thumbnails for the public gallery."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps

from build_site_manifest import main as build_manifest


ROOT = Path(__file__).resolve().parents[1]
TARGET_WIDTH = 520
QUALITY = 78
JOBS = [
    ("assets/card-front-backgrounds", "assets/card-thumbnails/backgrounds"),
    ("assets/card-front-final", "assets/card-thumbnails/final"),
]


def build_thumbnail(source: Path, destination: Path) -> bool:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_mtime >= source.stat().st_mtime:
        return False

    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((TARGET_WIDTH, TARGET_WIDTH), Image.Resampling.LANCZOS)
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
        image.save(destination, "WEBP", quality=QUALITY, method=6)
    return True


def main() -> None:
    written = 0
    for source_dir, target_dir in JOBS:
        for source in sorted((ROOT / source_dir).glob("*.png")):
            destination = ROOT / target_dir / f"{source.stem}.webp"
            if build_thumbnail(source, destination):
                written += 1

    print(f"Wrote {written} thumbnails")
    build_manifest()


if __name__ == "__main__":
    main()
