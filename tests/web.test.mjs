import test from "node:test";
import assert from "node:assert/strict";
import { estimateRunsPerWeek, parseCron, CronError } from "../web/cron.js";
import { parseUsageReport, rankConsumers } from "../web/usage.js";
import { optimizeRoutines } from "../web/routines.js";

test("weekday morning cron runs five times a week", () => {
  assert.equal(estimateRunsPerWeek("0 8 * * 1-5"), 5);
});

test("every fifteen minutes is 672 runs a week", () => {
  assert.equal(estimateRunsPerWeek("*/15 * * * *"), 672);
});

test("bad cron is rejected", () => {
  assert.throws(() => parseCron("0 8 * *"), CronError);
});

test("usage parser ranks the top consumer", () => {
  const report = parseUsageReport(
    "Weekly usage: 72%\nGrok Bot: 85%\nStarship tracker: 2%, about 56 runs a week"
  );
  assert.equal(report.weeklyPercent, 72);
  assert.equal(rankConsumers(report)[0].name, "Grok Bot");
  assert.equal(report.items.find((item) => item.name === "Starship tracker").runsPerWeek, 56);
});

test("optimizer suggests an event trigger for a frequent poll", () => {
  const advice = optimizeRoutines([
    { name: "Starship tracker", cron: "*/15 * * * *", kind: "poll" },
  ]);
  const kinds = advice[0].suggestions.map((item) => item.kind);
  assert.ok(kinds.includes("event_trigger"));
  assert.ok(kinds.includes("less_often"));
});
