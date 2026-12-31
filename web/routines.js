import {
  CronError,
  estimateRunsPerWeek,
  matchingHours,
  parseCron,
  runsOnWeekend,
} from "./cron.js";

const WAKING_START = 8;
const WAKING_END = 20;

export function optimizeRoutines(routines) {
  const duplicateKeys = duplicateNames(routines);
  return routines.map((routine) => advise(routine, duplicateKeys));
}

function advise(routine, duplicateKeys) {
  let estimated;
  let schedule;
  try {
    schedule = parseCron(routine.cron);
    estimated = estimateRunsPerWeek(routine.cron);
  } catch (error) {
    if (error instanceof CronError) {
      return { routine, runsPerWeek: null, suggestions: [], error: error.message };
    }
    throw error;
  }

  const runs = routine.runsPerWeek ?? estimated;
  const suggestions = [];
  const kind = (routine.kind || "schedule").trim().toLowerCase();

  if (kind === "poll" || runs >= 48) {
    suggestions.push({
      kind: "event_trigger",
      title: "Switch polling to an event trigger",
      detail:
        "Ask the Bot to run when something happens (a Slack phrase, a GitHub event, new mail, a webhook) instead of checking on a timer.",
      tradeoff:
        "You hear about changes when they happen, but quiet periods no longer get a regular check-in. Narrow the trigger so a busy channel does not start a run for every message.",
    });
  }

  if (runs >= 14) {
    const slower = slowerCron(routine.cron);
    suggestions.push({
      kind: "less_often",
      title: "Run less often",
      detail: "A slower timer spends less of the weekly pool on the same job.",
      tradeoff: "Updates arrive later. Fine for a digest; weaker if you need a fast alert.",
      suggestedCron: slower,
      estimatedRunsPerWeek: slower ? estimateRunsPerWeek(slower) : null,
    });
  }

  const hours = [...matchingHours(routine.cron)];
  if (hours.some((hour) => hour < WAKING_START || hour > WAKING_END)) {
    const waking = wakingHoursCron(routine.cron);
    suggestions.push({
      kind: "waking_hours",
      title: "Keep it to waking hours",
      detail: `This schedule can run outside ${WAKING_START}:00–${WAKING_END}:59. Night runs still spend usage while you are asleep.`,
      tradeoff: "Overnight issues wait until morning. Use an event trigger if a night alert truly matters.",
      suggestedCron: waking,
      estimatedRunsPerWeek: waking ? estimateRunsPerWeek(waking) : null,
    });
  }

  if (runsOnWeekend(routine.cron)) {
    const weekday = weekdaysCron(routine.cron);
    suggestions.push({
      kind: "weekdays_only",
      title: "Weekdays only",
      detail: "Weekend runs often repeat Friday's picture unless the job is time-critical.",
      tradeoff: "Saturday and Sunday changes wait until Monday.",
      suggestedCron: weekday,
      estimatedRunsPerWeek: weekday ? estimateRunsPerWeek(weekday) : null,
    });
  }

  if (duplicateKeys.has(routine.name.trim().toLowerCase())) {
    suggestions.push({
      kind: "merge_duplicates",
      title: "Merge duplicate routines",
      detail: "Another routine has the same name. Two copies of one job spend usage twice.",
      tradeoff: "You keep one owner Bot and one schedule, so edit that remaining routine with care.",
    });
  }

  return { routine, runsPerWeek: runs, suggestions, schedule };
}

function duplicateNames(routines) {
  const counts = new Map();
  for (const routine of routines) {
    const key = routine.name.trim().toLowerCase();
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  return new Set([...counts.entries()].filter(([, count]) => count > 1).map(([key]) => key));
}

function slowerCron(expression) {
  const schedule = parseCron(expression);
  const minutes = [...schedule.minutes].sort((a, b) => a - b);
  const hours = [...schedule.hours].sort((a, b) => a - b);
  if (minutes.length >= 4) return `0 * * * ${dowField(schedule)}`;
  if (hours.length >= 12) return `${minutes[0]} 8-20/2 * * ${dowField(schedule)}`;
  if (hours.length > 1) return `${minutes[0]} 9 * * ${dowField(schedule)}`;
  return `${minutes[0]} ${hours[0]} * * 1-5`;
}

function wakingHoursCron(expression) {
  const schedule = parseCron(expression);
  const minute = [...schedule.minutes].sort((a, b) => a - b)[0];
  const hours = [...schedule.hours].sort((a, b) => a - b).filter((hour) => hour >= WAKING_START && hour <= WAKING_END);
  let hourField;
  if (!hours.length) hourField = `${WAKING_START}-${WAKING_END}`;
  else if (hours.length > 1 && hours.every((hour, index) => hour === hours[0] + index)) {
    hourField = `${hours[0]}-${hours[hours.length - 1]}`;
  } else if (hours.length === 1) hourField = String(hours[0]);
  else hourField = hours.join(",");
  return `${minute} ${hourField} * * ${dowField(schedule)}`;
}

function weekdaysCron(expression) {
  const schedule = parseCron(expression);
  return `${compact(schedule.minutes, 0, 59)} ${compact(schedule.hours, 0, 23)} * * 1-5`;
}

function dowField(schedule) {
  if (schedule.dowStar) return "*";
  const days = [...schedule.daysOfWeek].filter((day) => day !== 7).sort((a, b) => a - b);
  return compact(days, 0, 6);
}

function compact(values, minimum, maximum) {
  const ordered = [...values].sort((a, b) => a - b);
  if (ordered.length === maximum - minimum + 1 && ordered[0] === minimum && ordered[ordered.length - 1] === maximum) {
    return "*";
  }
  if (ordered.length > 1 && ordered.every((value, index) => value === ordered[0] + index)) {
    return `${ordered[0]}-${ordered[ordered.length - 1]}`;
  }
  return ordered.join(",");
}
