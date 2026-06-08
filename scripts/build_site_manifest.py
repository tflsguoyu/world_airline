#!/usr/bin/env python3
"""Build the static asset manifest used by GitHub Pages."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "assets" / "site-manifest.json"
DIRECTORIES = {
    "assets/card-front-backgrounds": ("*.png",),
    "assets/card-front-final": ("*.png",),
    "assets/card-thumbnails/backgrounds": ("*.webp",),
    "assets/card-thumbnails/final": ("*.webp",),
}


def asset_files(relative_dir: str, patterns: tuple[str, ...]) -> list[str]:
    directory = ROOT / relative_dir
    files: list[str] = []
    for pattern in patterns:
        files.extend(path.name for path in directory.glob(pattern))
    return sorted(files)


def main() -> None:
    directories = {
        relative_dir: asset_files(relative_dir, patterns)
        for relative_dir, patterns in DIRECTORIES.items()
    }
    manifest = {
        "version": 1,
        "directories": directories,
        "counts": {relative_dir: len(files) for relative_dir, files in directories.items()},
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {MANIFEST_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
