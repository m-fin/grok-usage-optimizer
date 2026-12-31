"""Parse a pasted weekly usage report and rank the biggest consumers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

WEEKLY_RE = re.compile(
    r"(?:weekly usage|usage this week|used)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*%",
    re.IGNORECASE,
)
WEEKLY_ALT_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*%\s*(?:used|of (?:your )?weekly)",
    re.IGNORECASE,
)
RESET_RE = re.compile(
    r"(?:resets?(?:\s+on)?|it resets(?:\s+in)?)\s*[:\-]?\s*(.+)$",
    re.IGNORECASE,
)
ITEM_RE = re.compile(
    r"([^,:\n]+?)\s*:\s*(\d+(?:\.\d+)?)\s*%",
    re.IGNORECASE,
)
RUNS_RE = re.compile(
    r"(?:about\s+)?(\d+)\s+runs?(?:\s+a|\s+per)?\s+week",
    re.IGNORECASE,
)
SKIP_NAMES = {
    "weekly usage",
    "usage",
    "usage this week",
    "used",
    "resets",
    "reset",
}


@dataclass
class UsageItem:
    name: str
    percent: float
    runs_per_week: int | None = None


@dataclass
class UsageReport:
    weekly_percent: float | None = None
    reset_text: str | None = None
    items: list[UsageItem] = field(default_factory=list)
    raw: str = ""


def parse_usage_report(text: str) -> UsageReport:
    report = UsageReport(raw=text)
    if not text or not text.strip():
        return report

    weekly = WEEKLY_RE.search(text) or WEEKLY_ALT_RE.search(text)
    if weekly:
        report.weekly_percent = _number(weekly.group(1))

    for line in text.splitlines():
        reset = RESET_RE.search(line.strip())
        if reset and report.reset_text is None:
            report.reset_text = reset.group(1).strip()

    chunks = _chunks(text)
    last_item: UsageItem | None = None
    seen: dict[str, UsageItem] = {}
    for chunk in chunks:
        item_match = ITEM_RE.search(chunk)
        runs_match = RUNS_RE.search(chunk)
        if item_match:
            name = item_match.group(1).strip(" -•\t")
            if name.lower() in SKIP_NAMES:
                last_item = None
                continue
            item = UsageItem(name=name, percent=_number(item_match.group(2)))
            if runs_match:
                item.runs_per_week = int(runs_match.group(1))
            key = name.lower()
            seen[key] = item
            last_item = item
        elif runs_match and last_item is not None:
            last_item.runs_per_week = int(runs_match.group(1))

    report.items = list(seen.values())
    return report


def rank_consumers(report: UsageReport) -> list[UsageItem]:
    return sorted(report.items, key=lambda item: (-item.percent, item.name.lower()))


def format_usage_report(report: UsageReport) -> str:
    lines = ["Usage snapshot", ""]
    if report.weekly_percent is None:
        lines.append("Weekly usage: not found in the pasted text")
    else:
        lines.append(f"Weekly usage: {_fmt_num(report.weekly_percent)}%")
        leftover = max(0.0, 100.0 - float(report.weekly_percent))
        lines.append(f"About {_fmt_num(leftover)}% of this week's included pool is still left.")
    if report.reset_text:
        lines.append(f"Reset: {report.reset_text}")
    lines.append("")
    ranked = rank_consumers(report)
    if not ranked:
        lines.append("No named bots or routines were found.")
        lines.append(
            "Paste lines like: Grok Bot: 85%, Starship tracker: 2%, about 56 runs a week"
        )
        return "\n".join(lines)

    lines.append("Biggest shares in this report:")
    for index, item in enumerate(ranked, start=1):
        extra = ""
        if item.runs_per_week is not None:
            extra = f", about {item.runs_per_week} runs a week"
        marker = "  <-- top consumer" if index == 1 else ""
        lines.append(
            f"{index}. {item.name}: {_fmt_num(item.percent)}%{extra}{marker}"
        )
    lines.append("")
    lines.append(
        "Tip: start with the top name. Pause unused routines, widen busy schedules, "
        "and keep first-party models for included usage. Check live numbers at "
        "https://grok.com/dashboard."
    )
    return "\n".join(lines)


def _chunks(text: str) -> list[str]:
    chunks: list[str] = []
    for line in text.splitlines():
        if line.count("%") > 1 or ("," in line and ITEM_RE.search(line)):
            chunks.extend(part.strip() for part in line.split(",") if part.strip())
        elif line.strip():
            chunks.append(line.strip())
    return chunks


def _number(text: str) -> float | int:
    value = float(text)
    return int(value) if value.is_integer() else value


def _fmt_num(value: float | int) -> str:
    if isinstance(value, float) and not value.is_integer():
        return f"{value:.1f}"
    return str(int(value))
