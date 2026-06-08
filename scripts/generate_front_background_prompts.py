#!/usr/bin/env python3
from __future__ import annotations

import re
import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "PROJECT_SUMMARY.md"
PROMPT_DIR = ROOT / "assets" / "card-front-background-prompts"
BACKGROUND_DIR = ROOT / "assets" / "card-front-backgrounds"
FINAL_SCRIPT = ROOT / "scripts" / "composite_final_front_cards.py"


def slugify(value: str) -> str:
    value = value.lower().replace("'", "")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def read_template(summary_text: str) -> str:
    heading = "## Background Prompt Template"
    start = summary_text.index(heading)
    fence_start = summary_text.index("```text", start) + len("```text")
    fence_end = summary_text.index("```", fence_start)
    return summary_text[fence_start:fence_end].strip()


def read_cards(summary_text: str) -> list[dict[str, str]]:
    heading_match = re.search(r"^## \d+ Background Prompt Data$", summary_text, re.MULTILINE)
    if not heading_match:
        raise ValueError("Could not find Background Prompt Data heading")
    heading = heading_match.group(0)
    start = summary_text.index(heading)
    next_heading = summary_text.index("\n## ", start + len(heading))
    table = summary_text[start:next_heading].splitlines()
    cards: list[dict[str, str]] = []
    for line in table:
        if not line.startswith("|") or "---" in line or line.startswith("| ID "):
            continue
        parts = [part.strip().strip("`") for part in line.strip().strip("|").split("|")]
        if len(parts) != 6:
            continue
        card_id, airline, aircraft, airport_code, airport_name, palette = parts
        cards.append(
            {
                "id": card_id,
                "airline": airline,
                "aircraft": aircraft,
                "airport_code": airport_code,
                "airport_name": airport_name,
                "palette": palette,
                "slug": slugify(airline),
            }
        )
    return cards


def read_final_slugs() -> dict[str, str]:
    source = FINAL_SCRIPT.read_text()
    module = ast.parse(source)
    for node in module.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "CARDS":
                    rows = ast.literal_eval(node.value)
                    return {str(row[0]): str(row[1]) for row in rows}
    return {}


def render_prompt(template: str, card: dict[str, str]) -> str:
    airport_full = f"{card['airport_name']} ({card['airport_code']})"
    return (
        template.replace("{AIRLINE}", card["airline"])
        .replace("{AIRCRAFT}", card["aircraft"])
        .replace("{AIRPORT_CODE}", card["airport_code"])
        .replace("{AIRPORT_NAME}", card["airport_name"])
        .replace("{AIRPORT_FULL}", airport_full)
    )


def write_manifest(cards: list[dict[str, str]]) -> None:
    lines = [
        "# Front Background Prompt Queue",
        "",
        "Generate these first as pure background artwork. Save each selected PNG into:",
        f"`{BACKGROUND_DIR}`",
        "",
        "Expected output names:",
        "",
        "| Card | Prompt | Background PNG |",
        "|---|---|---|",
    ]
    for card in cards:
        prompt_name = f"{card['id']}-{card['slug']}-background.prompt.md"
        output_name = f"{card['id']}-{card['slug']}-background.png"
        lines.append(f"| {card['id']} | `{prompt_name}` | `{output_name}` |")
    (PROMPT_DIR / "README.md").write_text("\n".join(lines) + "\n")


def main() -> None:
    summary_text = SUMMARY.read_text()
    template = read_template(summary_text)
    cards = read_cards(summary_text)
    final_slugs = read_final_slugs()
    PROMPT_DIR.mkdir(parents=True, exist_ok=True)
    BACKGROUND_DIR.mkdir(parents=True, exist_ok=True)
    for path in PROMPT_DIR.glob("*.prompt.md"):
        path.unlink()

    (PROMPT_DIR / "final-front-template-v1.prompt.md").write_text(template + "\n")
    for card in cards:
        card["slug"] = final_slugs.get(card["id"], card["slug"])
        prompt = render_prompt(template, card)
        path = PROMPT_DIR / f"{card['id']}-{card['slug']}-background.prompt.md"
        path.write_text(prompt + "\n")
        print(path)
    write_manifest(cards)
    print(PROMPT_DIR / "README.md")


if __name__ == "__main__":
    main()
