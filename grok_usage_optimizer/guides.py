"""Load official-source guides for finding more usage and stretching Grok Build."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = [
    Path(__file__).resolve().parent / "data" / "guides.json",
    ROOT / "web" / "guides.json",
]


def load_guides() -> dict:
    for path in CANDIDATES:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    raise FileNotFoundError("guides.json was not found")


def find_more_usage() -> str:
    data = load_guides()
    lines = [
        data["title_find_more"],
        "",
        data["disclaimer"],
        "",
        "Official places to check first:",
    ]
    for source in data["sources"]:
        lines.append(f"- {source['label']}: {source['url']}")
    lines.append("")
    for section in data["find_more"]:
        lines.append(section["heading"])
        lines.append(section["body"])
        if section.get("url"):
            lines.append(f"Check: {section['url']}")
        lines.append("")
    lines.append("Habits that use less of the included pool:")
    for tip in data["save_usage"]:
        lines.append(f"- {tip}")
    lines.append("")
    lines.append(data["no_tricks"])
    return "\n".join(lines).rstrip() + "\n"


def grok_build_tips() -> str:
    data = load_guides()
    lines = [data["title_build"], "", data["disclaimer"], ""]
    for tip in data["build_tips"]:
        lines.append(f"- {tip['title']}: {tip['body']}")
        if tip.get("url"):
            lines.append(f"  {tip['url']}")
    lines.append("")
    lines.append(
        "Cloud agent docs: https://docs.grok.com/build/agents-window/cloud-agent"
    )
    lines.append(
        "Best practices: https://docs.grok.com/build/agents-window/cloud-agent/best-practices"
    )
    return "\n".join(lines).rstrip() + "\n"
