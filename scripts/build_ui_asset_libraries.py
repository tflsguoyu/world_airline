#!/usr/bin/env python3
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from composite_final_front_cards import CARDS  # noqa: E402

UI_DIR = ROOT / "assets" / "ui"
OLD_ALLIANCE_DIR = UI_DIR / "alliance-icons"
OLD_FLAG_DIR = UI_DIR / "country-flags"
ALLIANCE_DIR = UI_DIR / "alliance-svg"
COUNTRY_DIR = UI_DIR / "country-svg"

ALLIANCE_SOURCE_FILES = {
    "star-alliance": "alliance-star-alliance.svg",
    "skyteam": "alliance-skyteam.svg",
    "oneworld": "alliance-oneworld.svg",
    "independent": "alliance-independent.svg",
    "cargo-network": "X01-fedex-express-alliance.svg",
}

ALLIANCE_LABELS = {
    "star-alliance": "Star Alliance",
    "skyteam": "SkyTeam",
    "oneworld": "oneworld",
    "independent": "Independent / no global alliance",
    "cargo-network": "Cargo network",
}

ALLIANCE_FILE_NAMES = {
    "star-alliance": "star-alliance.svg",
    "skyteam": "skyteam.svg",
    "oneworld": "oneworld.svg",
    "independent": "independent.svg",
    "cargo-network": "cargo-network.svg",
}

ALLIANCE_OVERRIDES = {
    "B08": "oneworld",
    "C09": "independent",
    "C04": "skyteam",
    "E04": "independent",
    "F03": "star-alliance",
    "F05": "star-alliance",
    "G01": "star-alliance",
    "G05": "star-alliance",
    "G06": "star-alliance",
    "G07": "independent",
    "H02": "oneworld",
    "H09": "oneworld",
    "J04": "skyteam",
    "K01": "star-alliance",
    "K03": "skyteam",
    "L01": "skyteam",
    "M01": "star-alliance",
    "M02": "skyteam",
    "M03": "star-alliance",
    "M04": "oneworld",
}


def asset_slug(card_id: str, slug: str) -> str:
    return "china-eastern" if card_id == "B07" else slug


def slugify(text: str) -> str:
    return (
        text.lower()
        .replace("&", "and")
        .replace("'", "")
        .replace(".", "")
        .replace("/", "-")
        .replace(" ", "-")
    )


def alliance_key_for(source_dir: Path, card_id: str, slug: str) -> str:
    path = source_dir / f"{card_id}-{asset_slug(card_id, slug)}-alliance.svg"
    text = path.read_text()
    if "Star Alliance" in text:
        return "star-alliance"
    if "SkyTeam" in text:
        return "skyteam"
    if "oneworld" in text:
        return "oneworld"
    if "Independent" in text or "no global alliance" in text:
        return "independent"
    if "cargo network" in text:
        return "cargo-network"
    raise ValueError(f"Could not determine alliance for {path}")


def country_name(country_label: str) -> str:
    return country_label.split("/", 1)[0].strip()


def write_readme(path: Path, title: str, intro: list[str], rows: list[tuple[str, ...]], headers: tuple[str, ...]) -> None:
    lines = [f"# {title}", ""]
    lines.extend(intro)
    lines.append("")
    lines.append("## Card Mapping")
    lines.append("")
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        lines.append("| " + " | ".join(f"`{cell}`" if cell.endswith(".svg") else cell for cell in row) + " |")
    lines.append("")
    path.write_text("\n".join(lines))


def load_card_asset_map(readme: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    if not readme.exists():
        return mapping
    for line in readme.read_text().splitlines():
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) < 2 or parts[0] in {"Card", "---"}:
            continue
        mapping[parts[0]] = parts[-1].strip("`")
    return mapping


def build_alliance_library() -> None:
    source_dir = OLD_ALLIANCE_DIR if OLD_ALLIANCE_DIR.exists() else ALLIANCE_DIR
    ALLIANCE_DIR.mkdir(parents=True, exist_ok=True)
    shared_svg: dict[str, str] = {}
    for key, source_name in ALLIANCE_SOURCE_FILES.items():
        source = source_dir / source_name
        if not source.exists():
            source = source_dir / ALLIANCE_FILE_NAMES[key]
        if not source.exists():
            continue
        shared_svg[key] = source.read_text()
    existing_mapping = load_card_asset_map(ALLIANCE_DIR / "README.md")
    filename_to_key = {filename: key for key, filename in ALLIANCE_FILE_NAMES.items()}
    rows: list[tuple[str, str, str]] = []
    for card_id, slug, _name, _local_name, _country in CARDS:
        source = source_dir / f"{card_id}-{asset_slug(card_id, slug)}-alliance.svg"
        if card_id in ALLIANCE_OVERRIDES:
            key = ALLIANCE_OVERRIDES[card_id]
        elif source.exists():
            key = alliance_key_for(source_dir, card_id, slug)
        elif card_id in existing_mapping:
            key = filename_to_key[existing_mapping[card_id]]
        else:
            key = "independent"
        rows.append((card_id, ALLIANCE_LABELS[key], ALLIANCE_FILE_NAMES[key]))

    for path in ALLIANCE_DIR.glob("*.svg"):
        path.unlink()
    for key, svg in shared_svg.items():
        (ALLIANCE_DIR / ALLIANCE_FILE_NAMES[key]).write_text(svg)

    write_readme(
        ALLIANCE_DIR / "README.md",
        "Alliance SVG Assets",
        [
            "This folder stores one SVG logo per airline alliance category.",
            "Per-card alliance usage is recorded in the table below.",
        ],
        rows,
        ("Card", "Alliance", "Alliance SVG"),
    )


def build_country_library() -> None:
    source_dir = OLD_FLAG_DIR if OLD_FLAG_DIR.exists() else COUNTRY_DIR
    COUNTRY_DIR.mkdir(parents=True, exist_ok=True)
    existing_mapping = load_card_asset_map(COUNTRY_DIR / "README.md")
    country_to_asset: dict[str, str] = {}
    country_to_svg: dict[str, str] = {}
    rows: list[tuple[str, str, str]] = []

    for card_id, slug, _name, _local_name, country_label in CARDS:
        country = country_name(country_label)
        output_name = f"{slugify(country)}.svg"
        if country not in country_to_asset:
            source = source_dir / f"{card_id}-{asset_slug(card_id, slug)}-flag.svg"
            if source.exists():
                country_to_svg[country] = source.read_text()
            elif (source_dir / output_name).exists():
                country_to_svg[country] = (source_dir / output_name).read_text()
            elif card_id in existing_mapping and (COUNTRY_DIR / existing_mapping[card_id]).exists():
                country_to_svg[country] = (COUNTRY_DIR / existing_mapping[card_id]).read_text()
                output_name = existing_mapping[card_id]
            else:
                raise FileNotFoundError(f"Missing country flag source for {card_id}: {source}")
            country_to_asset[country] = output_name
        rows.append((card_id, country, country_to_asset[country]))

    for path in COUNTRY_DIR.glob("*.svg"):
        path.unlink()
    for country, svg in country_to_svg.items():
        (COUNTRY_DIR / country_to_asset[country]).write_text(svg)

    write_readme(
        COUNTRY_DIR / "README.md",
        "Country SVG Assets",
        [
            "This folder stores one SVG flag per country or region used by the card UI.",
            "Per-card flag usage is recorded in the table below.",
        ],
        rows,
        ("Card", "Country", "Country SVG"),
    )


def main() -> None:
    build_alliance_library()
    build_country_library()


if __name__ == "__main__":
    main()
