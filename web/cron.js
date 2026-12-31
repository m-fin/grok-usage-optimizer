const MONTH_NAMES = {
  JAN: 1, FEB: 2, MAR: 3, APR: 4, MAY: 5, JUN: 6,
  JUL: 7, AUG: 8, SEP: 9, OCT: 10, NOV: 11, DEC: 12,
};
const DOW_NAMES = {
  SUN: 0, MON: 1, TUE: 2, WED: 3, THU: 4, FRI: 5, SAT: 6,
};

export class CronError extends Error {}

export function parseCron(expression) {
  const parts = expression.trim().split(/\s+/);
  if (parts.length !== 5) {
    throw new CronError(
      `Use a 5-part schedule: minute hour day-of-month month day-of-week. Got ${parts.length} part(s).`
    );
  }
  const [minute, hour, dom, month, dow] = parts;
  return {
    expression: expression.trim(),
    minutes: parseField(minute, 0, 59, {}),
    hours: parseField(hour, 0, 23, {}),
    daysOfMonth: parseField(dom, 1, 31, {}),
    months: parseField(month, 1, 12, MONTH_NAMES),
    daysOfWeek: parseField(dow, 0, 7, DOW_NAMES),
    domStar: dom === "*",
    dowStar: dow === "*",
  };
}

export function estimateRunsPerWeek(expression, weeks = 52) {
  const schedule = parseCron(expression);
  const start = Date.UTC(2026, 0, 5, 0, 0); // Monday
  const totalMinutes = weeks * 7 * 24 * 60;
  let count = 0;
  for (let offset = 0; offset < totalMinutes; offset += 1) {
    if (matches(schedule, new Date(start + offset * 60000))) count += 1;
  }
  const average = count / weeks;
  const rounded = Math.round(average);
  if (Math.abs(average - rounded) < 0.01) return rounded;
  return Math.round(average * 100) / 100;
}

export function matchingHours(expression) {
  return parseCron(expression).hours;
}

export function runsOnWeekend(expression) {
  const schedule = parseCron(expression);
  const start = Date.UTC(2026, 0, 5, 0, 0);
  for (let offset = 0; offset < 7 * 24 * 60; offset += 1) {
    const when = new Date(start + offset * 60000);
    const weekday = (when.getUTCDay() + 6) % 7; // Monday = 0
    if (weekday >= 5 && matches(schedule, when)) return true;
  }
  return false;
}

function matches(schedule, when) {
  const minute = when.getUTCMinutes();
  const hour = when.getUTCHours();
  const day = when.getUTCDate();
  const month = when.getUTCMonth() + 1;
  const cronDow = when.getUTCDay(); // Sunday = 0
  if (!schedule.minutes.has(minute)) return false;
  if (!schedule.hours.has(hour)) return false;
  if (!schedule.months.has(month)) return false;
  const domOk = schedule.daysOfMonth.has(day);
  const dowOk = schedule.daysOfWeek.has(cronDow) || (cronDow === 0 && schedule.daysOfWeek.has(7));
  if (!schedule.domStar && !schedule.dowStar) return domOk || dowOk;
  return domOk && dowOk;
}

function parseField(field, minimum, maximum, names) {
  const values = new Set();
  for (const part of field.split(",")) {
    for (const value of parsePart(part.trim(), minimum, maximum, names)) values.add(value);
  }
  if (!values.size) throw new CronError(`Empty cron field: ${field}`);
  return values;
}

function parsePart(part, minimum, maximum, names) {
  if (!part) throw new CronError("Empty cron field part");
  let step = 1;
  let base = part;
  if (part.includes("/")) {
    const [left, stepText] = part.split("/", 2);
    base = left;
    step = Number(stepText);
    if (!Number.isInteger(step) || step <= 0) throw new CronError(`Bad step in ${part}`);
  }
  let start;
  let end;
  if (base === "*") {
    start = minimum;
    end = maximum;
  } else if (base.includes("-")) {
    const [left, right] = base.split("-", 2);
    start = atom(left, names);
    end = atom(right, names);
  } else {
    start = end = atom(base, names);
  }
  if (start < minimum || end > maximum || start > end) {
    throw new CronError(`Value ${part} is outside ${minimum}-${maximum} or has a reversed range`);
  }
  const values = [];
  for (let value = start; value <= end; value += step) values.push(value);
  return values;
}

function atom(text, names) {
  const key = text.trim().toUpperCase();
  if (Object.prototype.hasOwnProperty.call(names, key)) return names[key];
  const value = Number(text);
  if (!Number.isInteger(value)) throw new CronError(`Could not read cron value ${text}`);
  return value;
}
