import { estimateRunsPerWeek } from "./cron.js";
import { optimizeRoutines } from "./routines.js";
import { parseUsageReport, rankConsumers } from "./usage.js";

const SAMPLE_USAGE = `Weekly usage: 72%
Resets: Monday 9:00 AM
Grok Bot: 85%
Starship tracker: 2%, about 56 runs a week
Inbox helper: 8%
Nightly digest: 5%, about 7 runs a week`;

const state = {
  guides: null,
  routines: [
    { name: "Starship tracker", cron: "*/15 * * * *", kind: "poll" },
    { name: "Inbox helper", cron: "0 * * * *", kind: "schedule" },
  ],
};

const tabs = document.querySelectorAll("[data-tab]");
const panels = document.querySelectorAll("[data-panel]");

tabs.forEach((tab) => {
  tab.addEventListener("click", () => showTab(tab.dataset.tab));
});

document.getElementById("fill-sample").addEventListener("click", () => {
  document.getElementById("usage-input").value = SAMPLE_USAGE;
  renderUsage();
});
document.getElementById("usage-input").addEventListener("input", renderUsage);
document.getElementById("add-routine").addEventListener("click", addRoutine);
document.getElementById("optimize-routines").addEventListener("click", renderAdvice);
document.getElementById("cron-try").addEventListener("click", renderCron);

init();

async function init() {
  showTab("usage");
  document.getElementById("usage-input").value = SAMPLE_USAGE;
  renderUsage();
  renderRoutineForm();
  try {
    const response = await fetch("guides.json");
    state.guides = await response.json();
    document.getElementById("disclaimer").textContent = state.guides.disclaimer;
    renderFindMore();
    renderTips();
  } catch (error) {
    document.getElementById("disclaimer").textContent =
      "Could not load the guide. Serve this folder with a local web server, then refresh.";
  }
}

function showTab(name) {
  tabs.forEach((tab) => tab.setAttribute("aria-selected", String(tab.dataset.tab === name)));
  panels.forEach((panel) => {
    panel.hidden = panel.dataset.panel !== name;
  });
}

function renderUsage() {
  const report = parseUsageReport(document.getElementById("usage-input").value);
  const ranked = rankConsumers(report);
  const box = document.getElementById("usage-result");
  const weekly =
    report.weeklyPercent == null
      ? "Weekly usage was not found in the pasted text."
      : `Weekly usage: ${report.weeklyPercent}%. About ${Math.max(0, 100 - report.weeklyPercent)}% of this week's included pool is still left.`;
  const reset = report.resetText ? `<p>Reset: ${escapeHtml(report.resetText)}</p>` : "";
  if (!ranked.length) {
    box.innerHTML = `<p>${weekly}</p>${reset}<p>No named bots or routines were found yet.</p>`;
    return;
  }
  const rows = ranked
    .map((item, index) => {
      const runs = item.runsPerWeek != null ? `, about ${item.runsPerWeek} runs a week` : "";
      const top = index === 0 ? ' <strong class="top"> · Top consumer</strong>' : "";
      const width = Math.max(4, Math.min(100, item.percent));
      return `<li>
        <div class="row-head"><span>${escapeHtml(item.name)}: ${item.percent}%${runs}${top}</span></div>
        <div class="bar" aria-hidden="true"><span style="width:${width}%"></span></div>
      </li>`;
    })
    .join("");
  box.innerHTML = `<p>${weekly}</p>${reset}<ol class="rank">${rows}</ol>
    <p class="hint">Start with the top name. Pause unused routines and widen busy schedules before you buy more usage. Live numbers: <a href="https://grok.com/dashboard">grok.com/dashboard</a>.</p>`;
}

function renderRoutineForm() {
  const list = document.getElementById("routine-list");
  list.innerHTML = state.routines
    .map(
      (routine, index) => `<fieldset class="routine">
        <legend>Routine ${index + 1}</legend>
        <label>Name <input data-field="name" data-index="${index}" value="${escapeAttr(routine.name)}"></label>
        <label>Cron schedule <input data-field="cron" data-index="${index}" value="${escapeAttr(routine.cron)}" spellcheck="false"></label>
        <label>Kind
          <select data-field="kind" data-index="${index}">
            <option value="schedule"${routine.kind === "schedule" ? " selected" : ""}>Schedule</option>
            <option value="poll"${routine.kind === "poll" ? " selected" : ""}>Polling / watch</option>
            <option value="event"${routine.kind === "event" ? " selected" : ""}>Event trigger</option>
          </select>
        </label>
        <button type="button" class="linkish" data-remove="${index}">Remove</button>
      </fieldset>`
    )
    .join("");
  list.querySelectorAll("input, select").forEach((field) => {
    field.addEventListener("input", onRoutineEdit);
    field.addEventListener("change", onRoutineEdit);
  });
  list.querySelectorAll("[data-remove]").forEach((button) => {
    button.addEventListener("click", () => {
      state.routines.splice(Number(button.dataset.remove), 1);
      renderRoutineForm();
    });
  });
}

function onRoutineEdit(event) {
  const index = Number(event.target.dataset.index);
  state.routines[index][event.target.dataset.field] = event.target.value;
}

function addRoutine() {
  state.routines.push({ name: "New routine", cron: "0 9 * * 1-5", kind: "schedule" });
  renderRoutineForm();
}

function renderAdvice() {
  const box = document.getElementById("routine-result");
  const advice = optimizeRoutines(state.routines);
  box.innerHTML = advice
    .map((item) => {
      if (item.error) {
        return `<article class="card"><h3>${escapeHtml(item.routine.name)}</h3><p>${escapeHtml(item.error)}</p></article>`;
      }
      const suggestions = item.suggestions.length
        ? item.suggestions
            .map((suggestion) => {
              const cron = suggestion.suggestedCron
                ? `<p>Try: <code>${escapeHtml(suggestion.suggestedCron)}</code>${
                    suggestion.estimatedRunsPerWeek != null
                      ? ` (~${suggestion.estimatedRunsPerWeek} runs a week)`
                      : ""
                  }</p>`
                : "";
              return `<div class="suggestion"><h4>${escapeHtml(suggestion.title)}</h4><p>${escapeHtml(
                suggestion.detail
              )}</p>${cron}<p><em>Trade-off:</em> ${escapeHtml(suggestion.tradeoff)}</p></div>`;
            })
            .join("")
        : "<p>This already looks fairly lean. Keep watching the usage report.</p>";
      return `<article class="card"><h3>${escapeHtml(item.routine.name)}</h3>
        <p>Schedule <code>${escapeHtml(item.routine.cron)}</code> · about ${item.runsPerWeek} runs a week</p>
        ${suggestions}</article>`;
    })
    .join("");
}

function renderCron() {
  const expression = document.getElementById("cron-input").value;
  const box = document.getElementById("cron-result");
  try {
    const runs = estimateRunsPerWeek(expression);
    box.textContent = `${expression} runs about ${runs} times a week.`;
  } catch (error) {
    box.textContent = error.message;
  }
}

function renderFindMore() {
  const data = state.guides;
  const sources = data.sources
    .map((source) => `<li><a href="${source.url}">${escapeHtml(source.label)}</a></li>`)
    .join("");
  const sections = data.find_more
    .map(
      (section) => `<article class="card"><h3>${escapeHtml(section.heading)}</h3>
        <p>${escapeHtml(section.body)}</p>
        ${section.url ? `<p><a href="${section.url}">Official page</a></p>` : ""}</article>`
    )
    .join("");
  const habits = data.save_usage.map((tip) => `<li>${escapeHtml(tip)}</li>`).join("");
  document.getElementById("find-more").innerHTML = `
    <p>${escapeHtml(data.no_tricks)}</p>
    <h3>Official places to check first</h3>
    <ul>${sources}</ul>
    ${sections}
    <h3>Habits that use less of the included pool</h3>
    <ul>${habits}</ul>`;
}

function renderTips() {
  const tips = state.guides.build_tips
    .map(
      (tip) => `<article class="card"><h3>${escapeHtml(tip.title)}</h3>
        <p>${escapeHtml(tip.body)}</p>
        ${tip.url ? `<p><a href="${tip.url}">Official page</a></p>` : ""}</article>`
    )
    .join("");
  document.getElementById("tips").innerHTML = tips;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function escapeAttr(value) {
  return escapeHtml(value).replaceAll("'", "&#39;");
}
