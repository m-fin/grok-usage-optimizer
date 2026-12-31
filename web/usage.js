const WEEKLY_RE = /(?:weekly usage|usage this week|used)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*%/i;
const WEEKLY_ALT_RE = /(\d+(?:\.\d+)?)\s*%\s*(?:used|of (?:your )?weekly)/i;
const RESET_RE = /(?:resets?(?:\s+on)?|it resets(?:\s+in)?)\s*[:\-]?\s*(.+)$/i;
const ITEM_RE = /([^,:\n]+?)\s*:\s*(\d+(?:\.\d+)?)\s*%/i;
const RUNS_RE = /(?:about\s+)?(\d+)\s+runs?(?:\s+a|\s+per)?\s+week/i;
const SKIP_NAMES = new Set([
  "weekly usage",
  "usage",
  "usage this week",
  "used",
  "resets",
  "reset",
]);

export function parseUsageReport(text) {
  const report = { weeklyPercent: null, resetText: null, items: [] };
  if (!text || !text.trim()) return report;

  const weekly = text.match(WEEKLY_RE) || text.match(WEEKLY_ALT_RE);
  if (weekly) report.weeklyPercent = number(weekly[1]);

  for (const line of text.split(/\n/)) {
    const reset = line.trim().match(RESET_RE);
    if (reset && report.resetText == null) report.resetText = reset[1].trim();
  }

  const seen = new Map();
  let lastItem = null;
  for (const chunk of chunks(text)) {
    const itemMatch = chunk.match(ITEM_RE);
    const runsMatch = chunk.match(RUNS_RE);
    if (itemMatch) {
      const name = itemMatch[1].trim().replace(/^[-•\s]+/, "");
      if (SKIP_NAMES.has(name.toLowerCase())) {
        lastItem = null;
        continue;
      }
      const item = { name, percent: number(itemMatch[2]), runsPerWeek: null };
      if (runsMatch) item.runsPerWeek = Number(runsMatch[1]);
      seen.set(name.toLowerCase(), item);
      lastItem = item;
    } else if (runsMatch && lastItem) {
      lastItem.runsPerWeek = Number(runsMatch[1]);
    }
  }
  report.items = [...seen.values()];
  return report;
}

export function rankConsumers(report) {
  return [...report.items].sort((a, b) => b.percent - a.percent || a.name.localeCompare(b.name));
}

function chunks(text) {
  const out = [];
  for (const line of text.split(/\n/)) {
    if ((line.match(/%/g) || []).length > 1 || (line.includes(",") && ITEM_RE.test(line))) {
      for (const part of line.split(",")) {
        if (part.trim()) out.push(part.trim());
      }
    } else if (line.trim()) {
      out.push(line.trim());
    }
  }
  return out;
}

function number(text) {
  const value = Number(text);
  return Number.isInteger(value) ? value : value;
}
