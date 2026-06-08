#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
import unicodedata
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from composite_final_front_cards import CARDS  # noqa: E402

UI_DIR = ROOT / "assets" / "ui"
AIRLINE_ICON_DIR = UI_DIR / "airline-icons"
AIRLINE_SVG_DIR = UI_DIR / "airline-svg"
CACHE_DIR = UI_DIR / ".cache"
AIRHEX_BASE_URL = "https://airhex.com/images/airline-logos/tail"
MAGICK = Path("/opt/miniconda3/bin/magick")

CUSTOM_TAIL_LOGO_SVGS = {
    # Airhex's public /tail/china-airlines.png currently resolves to the
    # China Southern blue-tail kapok mark, while the China Airlines page and
    # brand palette show the Taiwan carrier's white-tail pink plum blossom.
    "china-airlines": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="tail" x1="44" y1="28" x2="190" y2="230" gradientUnits="userSpaceOnUse">
      <stop stop-color="#ffffff"/>
      <stop offset=".72" stop-color="#f6f1f8"/>
      <stop offset="1" stop-color="#ded9ef"/>
    </linearGradient>
    <clipPath id="tailClip">
      <path d="M10 229 103 71c13-22 31-34 56-35l87-4-72 197H10Z"/>
    </clipPath>
    <g id="petal">
      <path d="M128 111c16-21 41-27 57-14 15 13 14 39-2 58-17 20-45 31-61 18-16-14-10-42 6-62Z"/>
    </g>
  </defs>
  <g clip-path="url(#tailClip)">
    <path d="M10 229 103 71c13-22 31-34 56-35l87-4-72 197H10Z" fill="url(#tail)"/>
    <path d="M10 229 103 71c10-17 24-28 41-33L70 134 37 229H10Z" fill="#d8d2ea" opacity=".45"/>
  </g>
  <g transform="translate(19 44) scale(.86)">
    <use href="#petal" fill="#df697d" transform="rotate(-90 128 147)"/>
    <use href="#petal" fill="#d95f74" transform="rotate(-18 128 147)"/>
    <use href="#petal" fill="#e58a98" transform="rotate(54 128 147)"/>
    <use href="#petal" fill="#d95b72" transform="rotate(126 128 147)"/>
    <use href="#petal" fill="#e79ba7" transform="rotate(198 128 147)"/>
    <circle cx="128" cy="147" r="25" fill="#fff8fb"/>
    <circle cx="128" cy="147" r="12" fill="#f4c8d1"/>
    <path d="M128 116c7 18 7 44 0 63M98 137c20 4 42 13 60 28M158 137c-20 4-42 13-60 28M111 177c11-18 23-34 35-50M145 177c-11-18-23-34-35-50" fill="none" stroke="#a42c3c" stroke-width="5" stroke-linecap="round" opacity=".9"/>
    <circle cx="128" cy="115" r="9" fill="#a42c3c"/>
    <circle cx="161" cy="139" r="9" fill="#a42c3c"/>
    <circle cx="149" cy="178" r="9" fill="#a42c3c"/>
    <circle cx="107" cy="178" r="9" fill="#a42c3c"/>
    <circle cx="95" cy="139" r="9" fill="#a42c3c"/>
  </g>
  <path d="M10 229 103 71c13-22 31-34 56-35l87-4-72 197H10Z" fill="none" stroke="#d4d7de" stroke-width="2"/>
</svg>''',
}

AIRHEX_SLUGS = {
    "delta-air-lines": "delta",
    "china-eastern-airlines": "china-eastern",
    "aeromexico": "aeromexico",
    "sas-scandinavian-airlines": "sas-scandinavian",
    "lot-polish-airlines": "lot-polish",
    "xiamenair": "xiamen-air",
    "azul-brazilian-airlines": "azul",
    "tway-air": "tway-air",
    "airdo": "air-do",
    "royal-brunei-airlines": "royal-brunei",
    "air-tahiti-nui": "air-tahiti-nui",
    "srilankan-airlines": "sri-lankan-airlines",
    "pakistan-international-airlines": "pia",
    "sky-airline-chile": "sky-airline",
}

CARD_TO_AIRLINE = {
    "S01": ("all-nippon-airways", "All Nippon Airways"),
    "S02": ("eva-air", "EVA Air"),
    "S03": ("westjet", "WestJet"),
    "S04": ("alaska-airlines", "Alaska Airlines"),
    "S05": ("brussels-airlines", "Brussels Airlines"),
    "S06": ("air-new-zealand", "Air New Zealand"),
    "S07": ("jetblue", "JetBlue"),
    "S08": ("china-airlines", "China Airlines"),
    "S09": ("scoot", "Scoot"),
    "S10": ("japan-airlines", "Japan Airlines"),
    "S11": ("finnair", "Finnair"),
    "S12": ("qantas", "Qantas"),
    "T01": ("brussels-airlines", "Brussels Airlines"),
    "T02": ("brussels-airlines", "Brussels Airlines"),
    "T03": ("etihad-airways", "Etihad Airways"),
    "T04": ("qatar-airways", "Qatar Airways"),
    "T05": ("emirates", "Emirates"),
    "T06": ("all-nippon-airways", "All Nippon Airways"),
    "T07": ("eva-air", "EVA Air"),
    "T08": ("tway-air", "T'way Air"),
    "T09": ("skymark-airlines", "Skymark Airlines"),
    "T10": ("airdo", "AIRDO"),
    "T11": ("alaska-airlines", "Alaska Airlines"),
    "T12": ("china-eastern-airlines", "China Eastern Airlines"),
}


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return (
        text.lower()
        .replace("&", "and")
        .replace("'", "")
        .replace(".", "")
        .replace("/", "-")
        .replace(" ", "-")
    )


def airline_for_card(card: tuple[str, str, str, str, str]) -> tuple[str, str]:
    card_id, slug, name, _local_name, _country = card
    if card_id in CARD_TO_AIRLINE:
        return CARD_TO_AIRLINE[card_id]
    return slug, name


def airhex_slug_for(airline_slug: str) -> str:
    return AIRHEX_SLUGS.get(airline_slug, airline_slug)


def collect_airline_sources() -> dict[str, dict[str, str]]:
    sources: dict[str, dict[str, str]] = {}
    for card in CARDS:
        airline_slug, title = airline_for_card(card)
        airhex_slug = airhex_slug_for(airline_slug)
        sources.setdefault(
            airline_slug,
            {
                "title": title,
                "airhex_slug": airhex_slug,
                "png": f"{airhex_slug}-tail-logo.png",
                "svg": f"{airline_slug}-airline.svg",
            },
        )
    return sources


def download_tail_logo(airline_slug: str, airhex_slug: str, filename: str) -> bool:
    destination = AIRLINE_ICON_DIR / filename
    if airline_slug in CUSTOM_TAIL_LOGO_SVGS:
        AIRLINE_ICON_DIR.mkdir(parents=True, exist_ok=True)
        magick = str(MAGICK if MAGICK.exists() else "magick")
        result = subprocess.run(
            [magick, "-background", "none", "svg:-", "png32:" + str(destination)],
            input=CUSTOM_TAIL_LOGO_SVGS[airline_slug],
            check=False,
            text=True,
            capture_output=True,
        )
        if result.returncode == 0:
            print(f"generated custom {airline_slug} -> {destination}")
            return True
        print(f"warning: could not generate custom {airline_slug}", file=sys.stderr)
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)
        return False

    temporary = destination.with_suffix(".download")
    url = f"{AIRHEX_BASE_URL}/{airhex_slug}.png"
    AIRLINE_ICON_DIR.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["curl", "-fsSL", "--retry", "2", "-o", str(temporary), url],
        check=False,
        text=True,
        capture_output=True,
    )
    if result.returncode == 0:
        temporary.replace(destination)
        print(f"downloaded {airline_slug}: {url} -> {destination}")
        return True
    if temporary.exists():
        temporary.unlink()
    print(f"warning: could not download {airline_slug} from {url}", file=sys.stderr)
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
    return False


def fallback_palette(seed: str) -> list[tuple[int, int, int]]:
    value = sum(ord(char) for char in seed)
    return [
        ((value * 37) % 180 + 35, (value * 17) % 150 + 35, (value * 53) % 180 + 35),
        ((value * 11) % 120 + 80, (value * 43) % 120 + 80, (value * 29) % 120 + 80),
        (238, 242, 247),
    ]


def hex_color(color: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*color)


def initials(title: str) -> str:
    words = [word for word in title.replace("'", "").replace("-", " ").split() if word.lower() not in {"airlines", "airways", "air"}]
    return "".join(word[0] for word in words[:2]).upper() or title[:2].upper()


def fallback_svg(title: str, airline_slug: str) -> str:
    primary, secondary, accent = [hex_color(color) for color in fallback_palette(airline_slug)]
    mark = initials(title)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img" aria-labelledby="title desc">
  <title id="title">{title} fallback tail logo</title>
  <desc id="desc">Fallback SVG tail logo for {title}; used when no downloaded Airhex tail logo is available.</desc>
  <defs>
    <clipPath id="tailClip"><path d="M58 32h72c18 0 34 10 42 26l58 132c5 11-3 24-15 24H94c-9 0-17-6-20-15L38 55c-3-12 6-23 20-23Z"/></clipPath>
    <linearGradient id="base" x1="38" y1="30" x2="222" y2="218" gradientUnits="userSpaceOnUse">
      <stop stop-color="{primary}"/>
      <stop offset="1" stop-color="{secondary}"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#tailClip)">
    <rect width="256" height="256" fill="url(#base)"/>
    <path d="M42 205 218 44v46L92 210z" fill="{accent}" opacity=".88"/>
    <path d="M78 50h118v32H108z" fill="#ffffff" opacity=".2"/>
    <text x="136" y="157" text-anchor="middle" font-family="Arial, sans-serif" font-size="48" font-weight="700" fill="#ffffff">{mark}</text>
  </g>
  <path d="M58 32h72c18 0 34 10 42 26l58 132c5 11-3 24-15 24H94c-9 0-17-6-20-15L38 55c-3-12 6-23 20-23Z" fill="none" stroke="#d8dde2" stroke-width="2"/>
</svg>
'''


def point_path(points: np.ndarray) -> str:
    coords = points.reshape(-1, 2)
    if len(coords) < 3:
        return ""
    commands = [f"M{coords[0][0]:.1f} {coords[0][1]:.1f}"]
    commands.extend(f"L{x:.1f} {y:.1f}" for x, y in coords[1:])
    commands.append("Z")
    return " ".join(commands)


def polygon_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 3:
        return ""
    commands = [f"M{points[0][0]:.1f} {points[0][1]:.1f}"]
    commands.extend(f"L{x:.1f} {y:.1f}" for x, y in points[1:])
    commands.append("Z")
    return " ".join(commands)


def midpoint(a: tuple[float, float], b: tuple[float, float]) -> tuple[float, float]:
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def split_polygon_quarters(points: list[tuple[float, float]]) -> list[list[tuple[float, float]]]:
    if len(points) == 3:
        a, b, c = points
        ab = midpoint(a, b)
        bc = midpoint(b, c)
        ca = midpoint(c, a)
        return [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]

    if len(points) == 4:
        a, b, c, d = points
        ab = midpoint(a, b)
        bc = midpoint(b, c)
        cd = midpoint(c, d)
        da = midpoint(d, a)
        center = ((a[0] + b[0] + c[0] + d[0]) / 4, (a[1] + b[1] + c[1] + d[1]) / 4)
        return [[a, ab, center, da], [ab, b, bc, center], [center, bc, c, cd], [da, center, cd, d]]

    return [points]


def palette_size(pixel_count: int) -> int:
    if pixel_count > 14000:
        return 6
    if pixel_count > 8000:
        return 5
    return 4


def is_watermark_pixel(rgba: np.ndarray) -> np.ndarray:
    rgb = rgba[:, :, :3].astype(np.int16)
    alpha = rgba[:, :, 3]
    bright_white = (rgb[:, :, 0] > 210) & (rgb[:, :, 1] > 210) & (rgb[:, :, 2] > 210)
    neutral = (rgb.max(axis=2) - rgb.min(axis=2)) < 34
    return bright_white & neutral & (alpha < 190)


def tangram_polygons(bounds: tuple[int, int, int, int]) -> list[list[tuple[float, float]]]:
    x, y, w, h = bounds
    x0 = max(0.0, float(x) - 2.0)
    y0 = max(0.0, float(y) - 2.0)
    x1 = min(256.0, float(x + w) + 2.0)
    y1 = min(256.0, float(y + h) + 2.0)
    width = x1 - x0
    height = y1 - y0

    def p(px: float, py: float) -> tuple[float, float]:
        return (x0 + width * px, y0 + height * py)

    xs = [0.00, 0.18, 0.43, 0.67, 0.86, 1.00]
    ys = [0.00, 0.16, 0.38, 0.61, 0.83, 1.00]
    offsets = [
        [0.00, 0.06, -0.03, 0.04, -0.02, 0.00],
        [-0.04, 0.03, 0.07, -0.05, 0.02, 0.04],
        [0.05, -0.06, 0.02, 0.06, -0.04, -0.02],
        [-0.02, 0.05, -0.07, 0.03, 0.06, -0.03],
        [0.03, -0.04, 0.04, -0.06, 0.02, 0.05],
        [0.00, 0.03, -0.02, 0.04, -0.05, 0.00],
    ]

    def node(row: int, col: int) -> tuple[float, float]:
        nx = xs[col]
        ny = ys[row]
        if 0 < col < len(xs) - 1 and 0 < row < len(ys) - 1:
            nx += offsets[row][col] * 0.45
            ny += offsets[col][row] * 0.35
        return p(min(1.0, max(0.0, nx)), min(1.0, max(0.0, ny)))

    polygons: list[list[tuple[float, float]]] = []
    for row in range(len(ys) - 1):
        for col in range(len(xs) - 1):
            top_left = node(row, col)
            top_right = node(row, col + 1)
            bottom_right = node(row + 1, col + 1)
            bottom_left = node(row + 1, col)
            center = (
                (top_left[0] + top_right[0] + bottom_right[0] + bottom_left[0]) / 4
                + width * offsets[row][col] * 0.08,
                (top_left[1] + top_right[1] + bottom_right[1] + bottom_left[1]) / 4
                + height * offsets[col][row] * 0.08,
            )

            pattern = (row * 3 + col * 5) % 4
            if pattern == 0:
                base_polygons = [
                    [top_left, top_right, center],
                    [top_right, bottom_right, center],
                    [bottom_right, bottom_left, center],
                    [bottom_left, top_left, center],
                ]
            elif pattern == 1:
                base_polygons = [
                    [top_left, top_right, bottom_right],
                    [top_left, bottom_right, bottom_left],
                ]
            elif pattern == 2:
                base_polygons = [
                    [top_left, top_right, center, bottom_left],
                    [top_right, bottom_right, center],
                    [bottom_left, center, bottom_right],
                ]
            else:
                base_polygons = [
                    [top_left, top_right, center],
                    [top_right, bottom_right, bottom_left, center],
                    [bottom_left, top_left, center],
                ]

            for polygon in base_polygons:
                polygons.extend(split_polygon_quarters(polygon))

    return polygons


def nearest_cluster(color: np.ndarray, centers: np.ndarray, selected_clusters: list[int]) -> int:
    selected = centers[selected_clusters].astype(np.int16)
    distances = np.sum((selected - color.astype(np.int16)) ** 2, axis=1)
    return selected_clusters[int(np.argmin(distances))]


def vector_tail_logo_svg(title: str, airline_slug: str, png_path: Path) -> str:
    if not png_path.exists():
        return fallback_svg(title, airline_slug)

    image = Image.open(png_path).convert("RGBA").resize((256, 256), Image.Resampling.LANCZOS)
    rgba = np.array(image)
    alpha = rgba[:, :, 3]
    solid_mask = alpha >= 150
    solid_mask[is_watermark_pixel(rgba)] = False
    solid_mask = cv2.morphologyEx(solid_mask.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    solid_mask = cv2.morphologyEx(solid_mask, cv2.MORPH_CLOSE, np.ones((4, 4), np.uint8))
    valid = solid_mask > 0
    pixels = rgba[:, :, :3][valid]

    if len(pixels) < 128:
        return fallback_svg(title, airline_slug)

    k = min(palette_size(len(pixels)), len(np.unique(pixels.reshape(-1, 3), axis=0)))
    samples = pixels.astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1.0)
    _compactness, labels, centers = cv2.kmeans(samples, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    centers = centers.astype(np.uint8)

    label_image = np.full((256, 256), -1, dtype=np.int16)
    label_image[valid] = labels.flatten()
    cluster_sizes = np.bincount(labels.flatten(), minlength=k)
    cluster_order = sorted(range(k), key=lambda index: cluster_sizes[index], reverse=True)
    minimum_cluster_size = max(220, int(len(pixels) * 0.08))
    selected_clusters = [
        cluster_index
        for rank, cluster_index in enumerate(cluster_order)
        if rank < 4 or cluster_sizes[cluster_index] >= minimum_cluster_size
    ]

    contours, _hierarchy = cv2.findContours(solid_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)
    contours = [contour for contour in contours if cv2.contourArea(contour) >= 90]
    if not contours:
        return fallback_svg(title, airline_slug)

    clip_paths: list[str] = []
    all_points: list[np.ndarray] = []
    for contour in contours[:6]:
        epsilon = max(1.8, min(7.0, cv2.arcLength(contour, True) * 0.014))
        simplified = cv2.approxPolyDP(contour, epsilon, True)
        path_data = point_path(simplified)
        if path_data:
            clip_paths.append(f'      <path d="{path_data}"/>')
            all_points.append(simplified.reshape(-1, 2))

    if not clip_paths or not all_points:
        return fallback_svg(title, airline_slug)

    points = np.concatenate(all_points, axis=0)
    bounds = cv2.boundingRect(points.astype(np.int32))
    pieces: list[str] = []
    for polygon in tangram_polygons(bounds):
        piece_mask = np.zeros((256, 256), dtype=np.uint8)
        cv2.fillPoly(piece_mask, [np.array(polygon, dtype=np.int32)], 255)
        piece_valid = (piece_mask > 0) & valid
        if np.count_nonzero(piece_valid) < 12:
            continue
        piece_labels = label_image[piece_valid]
        counts = np.bincount(piece_labels[piece_labels >= 0], minlength=k)
        chosen = int(np.argmax(counts))
        if chosen not in selected_clusters:
            median_color = np.median(rgba[:, :, :3][piece_valid], axis=0)
            chosen = nearest_cluster(median_color, centers, selected_clusters)
        color = hex_color(tuple(int(channel) for channel in centers[chosen]))
        path_data = polygon_path(polygon)
        pieces.append(f'    <path d="{path_data}" fill="{color}"/>')

    if not pieces:
        return fallback_svg(title, airline_slug)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img" aria-labelledby="title desc">
  <title id="title">{title} tangram tail logo redraw</title>
  <desc id="desc">Tangram-style SVG redraw for {title}, generated as non-uniform quarter-split geometric color pieces from the downloaded Airhex tail logo without embedding the PNG.</desc>
  <defs>
    <clipPath id="markClip" clipPathUnits="userSpaceOnUse">
{chr(10).join(clip_paths)}
    </clipPath>
  </defs>
  <g shape-rendering="geometricPrecision">
  <g clip-path="url(#markClip)">
{chr(10).join(pieces)}
  </g>
  <g fill="none" stroke="#eef6fb" stroke-opacity=".18" stroke-width="1.4" clip-path="url(#markClip)">
{chr(10).join(piece.replace(' fill=', ' stroke-linejoin="round" fill="none" data-fill=') for piece in pieces)}
  </g>
  </g>
</svg>
'''


def write_airline_icons_readme(sources: dict[str, dict[str, str]], card_mapping: dict[str, str]) -> None:
    lines = [
        "# Airline Tail Logo Assets",
        "",
        "This folder stores one downloaded Airhex tail logo PNG per operating airline identity.",
        f"Source URL pattern: `{AIRHEX_BASE_URL}/{{airline-slug}}.png`.",
        "`china-airlines-tail-logo.png` is a local corrected source because Airhex's public tail image currently resolves to the China Southern mark.",
        "Per-card usage is recorded in the table below.",
        "",
        "## Card Mapping",
        "",
        "| Card | Airline | Tail Logo PNG |",
        "| --- | --- | --- |",
    ]
    for card_id, airline_slug in card_mapping.items():
        source = sources[airline_slug]
        png_path = AIRLINE_ICON_DIR / source["png"]
        png_label = f"`{source['png']}`" if png_path.exists() else "fallback SVG only"
        lines.append(f"| {card_id} | {source['title']} | {png_label} |")
    lines.append("")
    (AIRLINE_ICON_DIR / "README.md").write_text("\n".join(lines))


def write_airline_svg_readme(sources: dict[str, dict[str, str]], card_mapping: dict[str, str]) -> None:
    lines = [
        "# Airline SVG Assets",
        "",
        "This folder stores one clean redrawn SVG logo per operating airline identity.",
        "SVGs are regenerated from PNG tail logos in `../airline-icons/` as tangram-style vector pieces.",
        "Redraw rule: keep the airline-tail silhouette and core color rhythm recognizable; use small non-uniform quarter-split triangular or quadrilateral tangram pieces clipped to the mark silhouette; vary piece sizes and angles so the mark does not look like an even grid; remove Airhex watermark noise; avoid pixel-grid sampling, tiny decorative fragments, or exact bitmap tracing.",
        "If no downloaded tail logo is available, a fallback SVG tail logo is generated directly.",
        "",
        "## Card Mapping",
        "",
        "| Card | Airline | Airline SVG |",
        "| --- | --- | --- |",
    ]
    for card_id, airline_slug in card_mapping.items():
        source = sources[airline_slug]
        lines.append(f"| {card_id} | {source['title']} | `{source['svg']}` |")
    lines.append("")
    (AIRLINE_SVG_DIR / "README.md").write_text("\n".join(lines))


def clear_generated_svgs() -> None:
    AIRLINE_SVG_DIR.mkdir(parents=True, exist_ok=True)
    for path in AIRLINE_SVG_DIR.glob("*.svg"):
        path.unlink()


def clear_cache() -> None:
    if not CACHE_DIR.exists():
        return
    for path in CACHE_DIR.glob("*-airline-192.png"):
        path.unlink()


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh Airhex tail logo PNGs and rebuild tangram-style vector airline SVG logos.")
    parser.add_argument("--skip-download", action="store_true", help="Only regenerate SVGs and READMEs from existing PNGs.")
    args = parser.parse_args()

    sources = collect_airline_sources()
    card_mapping = {card[0]: airline_for_card(card)[0] for card in CARDS}

    if not args.skip_download:
        for airline_slug, source in sources.items():
            download_tail_logo(airline_slug, source["airhex_slug"], source["png"])

    clear_generated_svgs()
    for airline_slug, source in sources.items():
        png_path = AIRLINE_ICON_DIR / source["png"]
        svg = vector_tail_logo_svg(source["title"], airline_slug, png_path)
        (AIRLINE_SVG_DIR / source["svg"]).write_text(svg)

    write_airline_icons_readme(sources, card_mapping)
    write_airline_svg_readme(sources, card_mapping)
    clear_cache()


if __name__ == "__main__":
    main()
