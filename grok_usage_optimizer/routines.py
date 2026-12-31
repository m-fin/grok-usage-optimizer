"""Suggest cheaper routine schedules and explain the trade-off."""

from __future__ import annotations

from dataclasses import dataclass, field

from grok_usage_optimizer.cron import (
    CronError,
    estimate_runs_per_week,
    matching_hours,
    parse_cron,
    runs_on_weekend,
)

WAKING_START = 8
WAKING_END = 20  # last hour that still counts as evening waking time


@dataclass
class Routine:
    name: str
    cron: str
    kind: str = "schedule"
    runs_per_week: float | int | None = None


@dataclass
class Suggestion:
    kind: str
    title: str
    detail: str
    tradeoff: str
    suggested_cron: str | None = None
    estimated_runs_per_week: float | int | None = None


@dataclass
class RoutineAdvice:
    routine: Routine
    runs_per_week: float | int | None
    suggestions: list[Suggestion] = field(default_factory=list)
    error: str | None = None


def optimize_routines(routines: list[Routine]) -> list[RoutineAdvice]:
    duplicate_keys = _duplicate_keys(routines)
    advice: list[RoutineAdvice] = []
    for routine in routines:
        advice.append(_advise(routine, duplicate_keys))
    return advice


def format_advice(items: list[RoutineAdvice]) -> str:
    if not items:
        return "No routines to review."
    blocks = ["Routine optimizer", ""]
    for item in items:
        blocks.append(f"{item.routine.name}")
        blocks.append(f"  Schedule: {item.routine.cron}")
        if item.error:
            blocks.append(f"  Could not read this schedule: {item.error}")
            blocks.append("")
            continue
        blocks.append(f"  About {item.runs_per_week} runs a week")
        if not item.suggestions:
            blocks.append("  This already looks fairly lean. Keep watching the usage report.")
        for suggestion in item.suggestions:
            blocks.append(f"  - {suggestion.title}")
            blocks.append(f"    {suggestion.detail}")
            if suggestion.suggested_cron:
                extra = ""
                if suggestion.estimated_runs_per_week is not None:
                    extra = f" (~{suggestion.estimated_runs_per_week} runs a week)"
                blocks.append(f"    Try: {suggestion.suggested_cron}{extra}")
            blocks.append(f"    Trade-off: {suggestion.tradeoff}")
        blocks.append("")
    blocks.append(
        "Each routine run spends usage. Official Grok Bot docs say to pause unused "
        "routines, widen schedules, and narrow busy triggers before raising a plan "
        "or buying credits. See https://docs.grok.com/grok-bot/skills-routines-and-automations"
    )
    return "\n".join(blocks).rstrip() + "\n"


def _advise(routine: Routine, duplicate_keys: set[str]) -> RoutineAdvice:
    try:
        parse_cron(routine.cron)
        estimated = estimate_runs_per_week(routine.cron)
    except CronError as exc:
        return RoutineAdvice(routine=routine, runs_per_week=None, error=str(exc))

    runs = routine.runs_per_week if routine.runs_per_week is not None else estimated
    suggestions: list[Suggestion] = []
    kind = (routine.kind or "schedule").strip().lower()

    if kind == "poll" or (isinstance(runs, (int, float)) and runs >= 48):
        suggestions.append(
            Suggestion(
                kind="event_trigger",
                title="Switch polling to an event trigger",
                detail=(
                    "Ask the Bot to run when something happens (a Slack phrase, a GitHub "
                    "event, new mail, a webhook) instead of checking on a timer."
                ),
                tradeoff=(
                    "You hear about changes when they happen, but quiet periods no longer "
                    "get a regular check-in. Narrow the trigger so a busy channel does not "
                    "start a run for every message."
                ),
            )
        )

    if isinstance(runs, (int, float)) and runs >= 14:
        slower = _slower_cron(routine.cron)
        slower_runs = estimate_runs_per_week(slower) if slower else None
        suggestions.append(
            Suggestion(
                kind="less_often",
                title="Run less often",
                detail="A slower timer spends less of the weekly pool on the same job.",
                tradeoff=(
                    "Updates arrive later. Fine for a digest; weaker if you need a fast alert."
                ),
                suggested_cron=slower,
                estimated_runs_per_week=slower_runs,
            )
        )

    hours = matching_hours(routine.cron)
    if any(hour < WAKING_START or hour > WAKING_END for hour in hours):
        waking = _waking_hours_cron(routine.cron)
        suggestions.append(
            Suggestion(
                kind="waking_hours",
                title="Keep it to waking hours",
                detail=(
                    f"This schedule can run outside {WAKING_START}:00–{WAKING_END}:59. "
                    "Night runs still spend usage while you are asleep."
                ),
                tradeoff="Overnight issues wait until morning. Use an event trigger if a night alert truly matters.",
                suggested_cron=waking,
                estimated_runs_per_week=estimate_runs_per_week(waking) if waking else None,
            )
        )

    if runs_on_weekend(routine.cron):
        weekday = _weekdays_cron(routine.cron)
        suggestions.append(
            Suggestion(
                kind="weekdays_only",
                title="Weekdays only",
                detail="Weekend runs often repeat Friday's picture unless the job is time-critical.",
                tradeoff="Saturday and Sunday changes wait until Monday.",
                suggested_cron=weekday,
                estimated_runs_per_week=estimate_runs_per_week(weekday) if weekday else None,
            )
        )

    if routine.name.strip().lower() in duplicate_keys:
        suggestions.append(
            Suggestion(
                kind="merge_duplicates",
                title="Merge duplicate routines",
                detail=(
                    "Another routine has the same name. Two copies of one job spend usage twice."
                ),
                tradeoff="You keep one owner Bot and one schedule, so edit that remaining routine with care.",
            )
        )

    return RoutineAdvice(routine=routine, runs_per_week=runs, suggestions=suggestions)


def _duplicate_keys(routines: list[Routine]) -> set[str]:
    counts: dict[str, int] = {}
    for routine in routines:
        key = routine.name.strip().lower()
        counts[key] = counts.get(key, 0) + 1
    return {key for key, count in counts.items() if count > 1}


def _slower_cron(expression: str) -> str | None:
    schedule = parse_cron(expression)
    minutes = sorted(schedule.minutes)
    hours = sorted(schedule.hours)
    if len(minutes) >= 4:
        return f"0 * * * {_dow_field(schedule)}"
    if len(hours) >= 12:
        return f"{minutes[0]} 8-20/2 * * {_dow_field(schedule)}"
    if len(hours) > 1:
        return f"{minutes[0]} 9 * * {_dow_field(schedule)}"
    return f"{minutes[0]} {hours[0]} * * 1-5"


def _waking_hours_cron(expression: str) -> str:
    schedule = parse_cron(expression)
    minute = sorted(schedule.minutes)[0]
    hours = [hour for hour in sorted(schedule.hours) if WAKING_START <= hour <= WAKING_END]
    if not hours:
        hour_field = f"{WAKING_START}-{WAKING_END}"
    elif hours == list(range(hours[0], hours[-1] + 1)) and len(hours) > 1:
        hour_field = f"{hours[0]}-{hours[-1]}"
    elif len(hours) == 1:
        hour_field = str(hours[0])
    else:
        hour_field = ",".join(str(hour) for hour in hours)
    return f"{minute} {hour_field} * * {_dow_field(schedule)}"


def _weekdays_cron(expression: str) -> str:
    schedule = parse_cron(expression)
    minute = _compact(schedule.minutes, 0, 59)
    hour = _compact(schedule.hours, 0, 23)
    return f"{minute} {hour} * * 1-5"


def _dow_field(schedule) -> str:
    if schedule.dow_star:
        return "*"
    days = sorted(day for day in schedule.days_of_week if day != 7)
    return _compact(days, 0, 6)


def _compact(values, minimum: int, maximum: int) -> str:
    ordered = sorted(values)
    if ordered == list(range(minimum, maximum + 1)):
        return "*"
    if len(ordered) > 1 and ordered == list(range(ordered[0], ordered[-1] + 1)):
        return f"{ordered[0]}-{ordered[-1]}"
    return ",".join(str(value) for value in ordered)
