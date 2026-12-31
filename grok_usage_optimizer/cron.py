"""Parse 5-field cron expressions and estimate runs per week."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

MONTH_NAMES = {
    "JAN": 1,
    "FEB": 2,
    "MAR": 3,
    "APR": 4,
    "MAY": 5,
    "JUN": 6,
    "JUL": 7,
    "AUG": 8,
    "SEP": 9,
    "OCT": 10,
    "NOV": 11,
    "DEC": 12,
}
DOW_NAMES = {
    "SUN": 0,
    "MON": 1,
    "TUE": 2,
    "WED": 3,
    "THU": 4,
    "FRI": 5,
    "SAT": 6,
}


class CronError(ValueError):
    """Raised when a cron expression cannot be parsed."""


@dataclass(frozen=True)
class CronSchedule:
    expression: str
    minutes: frozenset[int]
    hours: frozenset[int]
    days_of_month: frozenset[int]
    months: frozenset[int]
    days_of_week: frozenset[int]
    dom_star: bool
    dow_star: bool

    def matches(self, when: datetime) -> bool:
        if when.minute not in self.minutes:
            return False
        if when.hour not in self.hours:
            return False
        if when.month not in self.months:
            return False
        cron_dow = (when.weekday() + 1) % 7  # Sunday = 0
        dom_ok = when.day in self.days_of_month
        dow_ok = cron_dow in self.days_of_week or (
            cron_dow == 0 and 7 in self.days_of_week
        )
        if not self.dom_star and not self.dow_star:
            return dom_ok or dow_ok
        return dom_ok and dow_ok


def parse_cron(expression: str) -> CronSchedule:
    parts = expression.strip().split()
    if len(parts) != 5:
        raise CronError(
            "Use a 5-part schedule: minute hour day-of-month month day-of-week. "
            f"Got {len(parts)} part(s)."
        )
    minute, hour, dom, month, dow = parts
    return CronSchedule(
        expression=expression.strip(),
        minutes=frozenset(_parse_field(minute, 0, 59, {})),
        hours=frozenset(_parse_field(hour, 0, 23, {})),
        days_of_month=frozenset(_parse_field(dom, 1, 31, {})),
        months=frozenset(_parse_field(month, 1, 12, MONTH_NAMES)),
        days_of_week=frozenset(_parse_field(dow, 0, 7, DOW_NAMES)),
        dom_star=dom == "*",
        dow_star=dow == "*",
    )


def estimate_runs_per_week(expression: str, weeks: int = 52) -> float | int:
    schedule = parse_cron(expression)
    start = datetime(2026, 1, 5, 0, 0)  # a Monday
    total_minutes = weeks * 7 * 24 * 60
    count = 0
    for offset in range(total_minutes):
        if schedule.matches(start + timedelta(minutes=offset)):
            count += 1
    average = count / weeks
    rounded = round(average)
    if abs(average - rounded) < 0.01:
        return int(rounded)
    return round(average, 2)


def matching_hours(expression: str) -> set[int]:
    return set(parse_cron(expression).hours)


def runs_on_weekend(expression: str) -> bool:
    schedule = parse_cron(expression)
    start = datetime(2026, 1, 5, 0, 0)
    for offset in range(7 * 24 * 60):
        when = start + timedelta(minutes=offset)
        if when.weekday() >= 5 and schedule.matches(when):
            return True
    return False


def _parse_field(field: str, minimum: int, maximum: int, names: dict[str, int]) -> set[int]:
    values: set[int] = set()
    for part in field.split(","):
        values.update(_parse_part(part.strip(), minimum, maximum, names))
    if not values:
        raise CronError(f"Empty cron field: {field!r}")
    return values


def _parse_part(part: str, minimum: int, maximum: int, names: dict[str, int]) -> set[int]:
    if not part:
        raise CronError("Empty cron field part")
    step = 1
    if "/" in part:
        base, step_text = part.split("/", 1)
        try:
            step = int(step_text)
        except ValueError as exc:
            raise CronError(f"Bad step in {part!r}") from exc
        if step <= 0:
            raise CronError(f"Step must be positive in {part!r}")
    else:
        base = part

    if base == "*":
        start, end = minimum, maximum
    elif "-" in base:
        left, right = base.split("-", 1)
        start = _atom(left, names)
        end = _atom(right, names)
    else:
        start = end = _atom(base, names)

    if start < minimum or end > maximum or start > end:
        raise CronError(
            f"Value {part!r} is outside {minimum}-{maximum} or has a reversed range"
        )
    return set(range(start, end + 1, step))


def _atom(text: str, names: dict[str, int]) -> int:
    key = text.strip().upper()
    if key in names:
        return names[key]
    try:
        return int(text)
    except ValueError as exc:
        raise CronError(f"Could not read cron value {text!r}") from exc
