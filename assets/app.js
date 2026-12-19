"use strict";

const state = {
  data: null,
  suite: "all",
};

const BLOOD_KEYS = {
  grep: "bgrep",
  find: "bfd",
  du: "bdu",
  jq: "bjq",
  awk: "bawk",
};

function h(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value == null || value === false) continue;
    if (key === "class") {
      node.className = value;
    } else if (key === "text") {
      node.textContent = value;
    } else if (key.startsWith("on") && typeof value === "function") {
      node.addEventListener(key.slice(2), value);
    } else {
      node.setAttribute(key, value === true ? "" : String(value));
    }
  }
  for (const child of children.flat()) {
    if (child == null) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

function fmtMs(ms) {
  if (ms == null) return "—";
  if (ms >= 1000) return `${ms.toLocaleString(undefined, { maximumFractionDigits: 1, minimumFractionDigits: 1 })} ms`;
  return `${ms.toFixed(2)} ms`;
}

function fmtBytes(bytes) {
  let value = bytes;
  const units = ["B", "KiB", "MiB", "GiB"];
  for (const unit of units) {
    if (value < 1024 || unit === "GiB") {
      return unit === "B" ? `${Math.round(value)} B` : `${value.toFixed(1)} ${unit}`;
    }
    value /= 1024;
  }
  return `${bytes} B`;
}

function fmtDate(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZoneName: "short",
  });
}

function fmtRatio(ratio) {
  if (ratio == null) return "—";
  if (ratio >= 1) return `${ratio.toFixed(2)}× faster`;
  return `${(1 / ratio).toFixed(2)}× slower`;
}

function bloodKeyFor(result) {
  return BLOOD_KEYS[result.suite] || result.tools[0].key;
}

function entriesSorted(result) {
  const withTime = result.tools.filter((entry) => entry.median_ms != null);
  const withoutTime = result.tools.filter((entry) => entry.median_ms == null);
  withTime.sort((a, b) => a.median_ms - b.median_ms);
  return [...withTime, ...withoutTime];
}

function workloadAnalysis(result) {
  const bloodKey = bloodKeyFor(result);
  const blood = result.tools.find((entry) => entry.key === bloodKey) || result.tools[0];
  const timed = result.tools.filter((entry) => entry.median_ms != null);
  const equivalents = timed.filter((entry) => entry.key !== bloodKey);
  const fastestEquivalent =
    equivalents.length > 0
      ? equivalents.reduce((best, entry) => (entry.median_ms < best.median_ms ? entry : best))
      : null;
  const hasBloodTime = blood.median_ms != null;
  const ordered = [...timed].sort((a, b) => a.median_ms - b.median_ms);
  const bloodRank = hasBloodTime
    ? ordered.findIndex((entry) => entry.key === bloodKey) + 1
    : null;
  const advantage =
    hasBloodTime && fastestEquivalent
      ? fastestEquivalent.median_ms / blood.median_ms
      : null;
  return { bloodKey, blood, fastestEquivalent, bloodRank, advantage, ordered };
}

function showError(error) {
  const panel = document.getElementById("error-panel");
  const message = document.getElementById("error-message");
  const hint = document.getElementById("error-hint");
  panel.hidden = false;
  message.textContent = `results/results.json could not be loaded (${error.message}).`;
  if (window.location.protocol === "file:") {
    hint.textContent =
      "Browsers block fetch() from file:// URLs. Start the local server from the project root with ./serve.py, then open the URL it prints.";
  } else {
    hint.textContent =
      "Make sure results/results.json exists (run ./bench.py to generate it) and that you are serving the project root with ./serve.py.";
  }
}

function renderMeta(meta) {
  const host = meta.host || {};
  const corpus = meta.corpus || {};
  const items = [
    ["Generated", fmtDate(meta.timestamp)],
    [
      "Host",
      `${host.cpu || "unknown CPU"} · ${host.cores || "?"} cores · ${Math.round(host.memory_gib || 0)} GiB · ${host.os || ""} (${host.machine || ""})`,
    ],
    [
      "Corpus",
      `${Number(corpus.total_files || 0).toLocaleString()} files · ${fmtBytes(corpus.total_bytes || 0)} · text/ ${Number(corpus.text_files || 0).toLocaleString()} files, tree/ ${Number(corpus.tree_files || 0).toLocaleString()} files`,
    ],
    [
      "Method",
      `${meta.warmup} warmup + ${meta.runs} timed runs per command · median reported · stdout to /dev/null · output validated first`,
    ],
  ];
  const grid = document.getElementById("meta-grid");
  grid.replaceChildren(
    ...items.map(([label, value]) =>
      h("div", { class: "meta-item" }, h("dt", { text: label }), h("dd", { text: value }))
    )
  );
}

function renderStats(data) {
  const results = data.results;
  const total = results.length;
  const passed = results.filter((result) => result.status === "ok").length;
  let bloodFastest = 0;
  let bestWorkload = null;
  let bestAdvantage = 0;
  for (const result of results) {
    const analysis = workloadAnalysis(result);
    if (analysis.bloodRank === 1) bloodFastest += 1;
    if (analysis.advantage != null && analysis.advantage > bestAdvantage) {
      bestAdvantage = analysis.advantage;
      bestWorkload = result;
    }
  }
  const statItems = [
    {
      value: `${passed} / ${total}`,
      label: "Workloads passing correctness",
      sub: passed === total ? "all outputs matched the majority reference" : "see flagged workloads below",
      tone: passed === total ? "" : "blood",
    },
    {
      value: `${bloodFastest} / ${total}`,
      label: "Workloads won by a Blood-written tool",
      sub: "fastest median wall time in each workload",
      tone: bloodFastest === total ? "blood" : "",
    },
    {
      value: bestWorkload ? `${bestAdvantage.toFixed(1)}×` : "—",
      label: "Largest advantage over fastest equivalent",
      sub: bestWorkload
        ? `${bloodKeyFor(bestWorkload)} on ${bestWorkload.workload}`
        : "no timed comparisons",
      tone: "blood",
    },
    {
      value: Object.keys(data.meta.tools || {}).length.toString(),
      label: "Suites",
      sub: Object.keys(data.meta.tools || {}).join(" · "),
      tone: "",
    },
  ];
  const grid = document.getElementById("stat-grid");
  grid.replaceChildren(
    ...statItems.map((item) =>
      h(
        "div",
        { class: "stat-card" },
        h("span", { class: `stat-value ${item.tone}`, text: item.value }),
        h("span", { class: "stat-label", text: item.label }),
        h("span", { class: "stat-sub", text: item.sub })
      )
    )
  );
}

function renderFilters(data) {
  const counts = new Map();
  for (const result of data.results) {
    counts.set(result.suite, (counts.get(result.suite) || 0) + 1);
  }
  const suites = [...counts.keys()];
  const filters = document.getElementById("suite-filters");
  const makeButton = (suite, label) =>
    h("button", {
      class: "filter-btn",
      type: "button",
      "aria-pressed": state.suite === suite ? "true" : "false",
      text: label,
      onclick: () => {
        state.suite = suite;
        renderFilters(data);
        applyFilter();
      },
    });
  filters.replaceChildren(
    makeButton("all", `All (${data.results.length})`),
    ...suites.map((suite) => makeButton(suite, `${suite} (${counts.get(suite)})`))
  );
}

function renderSummary(data) {
  const body = document.getElementById("summary-body");
  const rows = data.results.map((result) => {
    const analysis = workloadAnalysis(result);
    const anchorId = `workload-${result.suite}-${result.workload}`;
    const check =
      result.status === "ok"
        ? h("span", { class: "status-badge ok", text: "ok" })
        : h("span", { class: "status-badge bad", text: result.status });
    const fastestText = analysis.fastestEquivalent
      ? `${analysis.fastestEquivalent.label} · ${fmtMs(analysis.fastestEquivalent.median_ms)}`
      : "—";
    const advantageText =
      analysis.advantage != null ? `${analysis.advantage.toFixed(2)}×` : "—";
    const rankText =
      analysis.bloodRank != null ? `${analysis.bloodRank}/${result.tools.length}` : "—";
    return h(
      "tr",
      { class: "summary-row", "data-suite": result.suite },
      h("td", {}, h("span", { class: "suite-pill", text: result.suite })),
      h(
        "td",
        {},
        h("a", {
          class: "workload-link",
          href: `#${anchorId}`,
          text: result.workload,
        })
      ),
      h("td", { class: "num" }, fmtMs(analysis.blood.median_ms)),
      h("td", { text: fastestText }),
      h("td", { class: "num", text: advantageText }),
      h("td", { class: "num", text: rankText }),
      h("td", {}, check)
    );
  });
  body.replaceChildren(...rows);
}

function renderWorkloads(data) {
  const list = document.getElementById("workload-list");
  const cards = data.results.map((result) => {
    const analysis = workloadAnalysis(result);
    const { bloodKey, blood, fastestEquivalent, bloodRank, advantage } = analysis;
    const anchorId = `workload-${result.suite}-${result.workload}`;
    const maxTime = analysis.ordered.length
      ? analysis.ordered[analysis.ordered.length - 1].median_ms
      : null;
    const status =
      result.status === "ok"
        ? h("span", { class: "status-badge ok", text: "ok" })
        : h("span", { class: "status-badge bad", text: result.status });

    const facts = [
      {
        label: "Blood-written tool",
        value: `${blood.label} · ${fmtMs(blood.median_ms)}`,
      },
      {
        label: "Fastest equivalent",
        value: fastestEquivalent
          ? `${fastestEquivalent.label} · ${fmtMs(fastestEquivalent.median_ms)}`
          : "—",
      },
      {
        label: "Advantage",
        value:
          advantage != null
            ? advantage >= 1
              ? `${advantage.toFixed(2)}× faster than fastest equivalent`
              : `${(1 / advantage).toFixed(2)}× slower than fastest equivalent`
            : "—",
      },
      {
        label: "Rank (Blood-written)",
        value: bloodRank != null ? `${bloodRank} of ${result.tools.length}` : "—",
      },
    ];

    const bars = entriesSorted(result).map((entry) => {
      const isBlood = entry.key === bloodKey;
      const failed = entry.median_ms == null;
      const width =
        !failed && maxTime && maxTime > 0
          ? Math.max(1.5, (entry.median_ms / maxTime) * 100)
          : 0;
      const ratioText = isBlood ? "baseline" : fmtRatio(entry.ratio_vs_blood);
      const metaBits = [
        h("span", { class: "time", text: fmtMs(entry.median_ms) }),
        h("span", { text: ratioText }),
      ];
      if (entry.status !== "ok") {
        metaBits.push(h("span", { class: "status-badge bad", text: entry.status }));
      }
      const details = [
        h("code", { text: entry.command }),
        h(
          "div",
          { class: "detail-stats" },
          entry.median_ms != null
            ? [
                h("span", { text: `min ${fmtMs(entry.min_ms)}` }),
                h("span", { text: `mean ${fmtMs(entry.mean_ms)}` }),
                h("span", { text: `stdev ${fmtMs(entry.stdev_ms)}` }),
                h("span", { text: `${entry.times_ms.length} runs` }),
              ]
            : h("span", { text: entry.error || "no timing" })
        ),
      ];
      if (entry.path) {
        details.push(h("div", { class: "detail-stats" }, h("span", { text: entry.path })));
      }
      return h(
        "li",
        { class: `bar-row ${isBlood ? "is-blood" : ""} ${failed ? "is-failed" : ""}` },
        h(
          "div",
          { class: "bar-head" },
          h(
            "span",
            { class: "tool-name" },
            entry.label,
            isBlood ? h("span", { class: "blood-tag", text: "Blood" }) : null
          ),
          h("span", { class: "bar-meta" }, ...metaBits)
        ),
        h("div", { class: "bar-track" }, h("div", { class: "bar-fill", style: `width: ${width.toFixed(2)}%` })),
        failed && entry.error ? h("p", { class: "bar-error", text: entry.error }) : null,
        h("details", { class: "row-details" }, h("summary", { text: "Command & timing detail" }), h("div", { class: "detail-body" }, ...details))
      );
    });

    return h(
      "article",
      {
        class: "workload-card",
        id: anchorId,
        "data-suite": result.suite,
      },
      h(
        "header",
        { class: "card-head" },
        h(
          "div",
          {},
          h(
            "div",
            { class: "card-title-line" },
            h("span", { class: "suite-pill", text: result.suite }),
            h("h3", { text: result.workload })
          ),
          h("p", { text: result.description })
        ),
        status
      ),
      h(
        "div",
        { class: "card-facts" },
        ...facts.map((fact) =>
          h(
            "div",
            { class: "fact" },
            h("span", { class: "fact-label", text: fact.label }),
            h("span", { class: "fact-value", text: fact.value })
          )
        )
      ),
      h("ol", { class: "bars" }, ...bars)
    );
  });
  list.replaceChildren(...cards);
}

function renderTools(meta) {
  const tools = meta.tools || {};
  const rows = [];
  for (const [suite, list] of Object.entries(tools)) {
    for (const tool of list) {
      rows.push(
        h(
          "tr",
          {},
          h("td", {}, h("span", { class: "suite-pill", text: suite })),
          h("td", { text: tool.label }),
          h("td", {}, h("code", { text: tool.path })),
          h("td", { text: tool.version || "—" })
        )
      );
    }
  }
  document.getElementById("tools-body").replaceChildren(...rows);
  const missing = meta.missing_tools || [];
  const missingEl = document.getElementById("missing-tools");
  if (missing.length) {
    missingEl.hidden = false;
    missingEl.textContent = `Missing tools (skipped): ${missing.join(", ")}`;
  }
}

function applyFilter() {
  const suite = state.suite;
  document.querySelectorAll(".summary-row, .workload-card").forEach((node) => {
    const show = suite === "all" || node.dataset.suite === suite;
    node.classList.toggle("is-hidden", !show);
  });
  const rows = [...document.querySelectorAll(".summary-row")];
  let previousVisible = null;
  for (const row of rows) {
    if (row.classList.contains("is-hidden")) continue;
    const startsSuite =
      previousVisible !== null && previousVisible.dataset.suite !== row.dataset.suite;
    row.classList.toggle("suite-start", startsSuite);
    previousVisible = row;
  }
  const count = state.data.results.filter((result) => suite === "all" || result.suite === suite).length;
  document.getElementById("overview-hint").textContent =
    suite === "all"
      ? `Showing all ${count} workloads across ${Object.keys(state.data.meta.tools || {}).length} suites. Click a workload name to jump to its chart.`
      : `Showing ${count} ${suite} workload${count === 1 ? "" : "s"}.`;
}

function render() {
  const data = state.data;
  renderMeta(data.meta);
  renderStats(data);
  renderFilters(data);
  renderSummary(data);
  renderWorkloads(data);
  renderTools(data.meta);
  applyFilter();
}

async function load() {
  try {
    const response = await fetch("./results/results.json", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status} ${response.statusText}`);
    }
    const data = await response.json();
    if (!data || !data.meta || !Array.isArray(data.results)) {
      throw new Error("unexpected JSON shape");
    }
    state.data = data;
    render();
  } catch (error) {
    showError(error);
  }
}

load();
