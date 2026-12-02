"use strict";
/*
 * Advisor demonstrations (shares app.js globals).
 *
 * Reads the frozen demonstration manifest (/api/demos) and recorded run timelines
 * (/api/demos/timelines). Everything shown is recorded data; researcher annotations are
 * labelled as such and kept apart from model output. Evaluation outcomes arrive only for
 * evaluator sessions. Every request carries a token so a late response for an earlier
 * selection never overwrites the current view.
 */
(function () {
  const D = {manifest: null, demo: null, kind: null, compare: [], method: null, mode: "replay", section: null, token: 0, timelines: null};
  const SVG = "http://www.w3.org/2000/svg";
  const COLORS = {model: "#257de0", tool: "#f47230", queue: "#c7cdd4", planning: "#7444c8", speculative: "#00b894"};

  const fmt = (v, d = 2) => (typeof v === "number" && Number.isFinite(v) ? v.toFixed(d) : "—");
  const methodLabel = (key) => D.manifest?.methods?.[key]?.label || {
    "e5-further-2w": "Further Optimized PARSEC-VL (E5 further), 2 workers",
    "e5-further-1w": "Further Optimized PARSEC-VL (E5 further), 1 worker",
    "e5-further-2w-reused": "E5 further, 2 workers (reused benchmark recording)",
    "e5-further-reused": "E5 further (reused benchmark recording)", "raw-reused": "Raw / OFF (reused benchmark recording)",
    "fixed-speculation-reused": "Fixed Speculation E4 (reused benchmark recording)",
    "e5-optimized-reused": "E5 optimized (reused benchmark recording)"}[key] || key;

  async function load() {
    const token = ++D.token;
    try {
      const data = await (await api("/api/demos", {evaluator: true})).json();
      if (token !== D.token) return;
      $("#demo-panel").classList.toggle("hidden", !data.available);
      if (!data.available) return;
      D.manifest = data.manifest;
      renderNav();
      window.StudioAdvisor?.setManifest(D.manifest);
      if (D.pending) { const pending = D.pending; D.pending = null; apply(pending); }
      else if (!D.demo && !D.section) select(D.manifest.demos[0].id);
    } catch (error) {
      if (token === D.token) $("#demo-status").textContent = `Demonstrations unavailable: ${error.message}`;
    }
  }

  function renderNav() {
    const nav = $("#demo-nav"); nav.replaceChildren();
    const add = (label, active, onClick, key) => {
      const button = el("button", "bench-domain", label); button.type = "button"; button.dataset.demo = key;
      button.setAttribute("aria-pressed", String(active)); button.onclick = onClick; nav.append(button);
    };
    for (const demo of D.manifest.demos) add(`${demo.id}. ${demo.title}`, D.demo?.id === demo.id && !D.section, () => select(demo.id), String(demo.id));
    add("6. Monte Carlo scaling", D.section === "montecarlo", () => showSection("montecarlo"), "montecarlo");
    add("7. Performance summary", D.section === "summary", () => showSection("summary"), "summary");
  }

  function select(id, {kind = null, compare = null, method = null} = {}) {
    const demo = D.manifest.demos.find((d) => d.id === Number(id));
    if (!demo) return;
    D.demo = demo; D.section = null; D.token += 1;
    D.kind = kind && demo.comparisons[kind] ? kind : Object.keys(demo.comparisons)[0] || null;
    const comparison = demo.comparisons[D.kind];
    const recorded = comparison ? Object.keys(comparison.recorded) : [];
    D.compare = (compare || comparison?.default || []).filter((m) => recorded.includes(m));
    D.method = method && recorded.includes(method) ? method : (D.compare[0] || recorded[0] || null);
    renderNav(); renderDemo();
    if (D.compare.length >= 2) renderCompare(); else $("#demo-compare").replaceChildren();
  }

  function renderDemo() {
    const demo = D.demo; const host = $("#demo-body"); host.replaceChildren();
    const head = el("div", "demo-head");
    head.append(el("h3", "", `${demo.id}. ${demo.title}`), el("p", "demo-contribution", demo.contribution));
    const identity = demo.comparisons[D.kind]?.identity || demo.identity || {};
    const facts = el("dl", "bench-facts");
    const rows = [
      ["Benchmark", identity.dataset ? `${identity.dataset} · official sample ${identity.dataset_index} · row ${identity.row_position}` : demo.benchmark],
      ["Task", identity.task_type ? `${identity.task_type} (${identity.answer_format}) · ${identity.image_count} image(s)` : demo.question],
      ["Input identity", (identity.input_images || []).map((i) => String(i).slice(0, 19)).join(", ")],
    ];
    for (const [k, v] of rows) if (v) facts.append(el("dt", "", k), el("dd", "", String(v)));
    head.append(facts);
    host.append(head);
    const notes = el("aside", "demo-annotation");
    notes.append(el("strong", "", "Researcher annotation — not model output"));
    const list = el("ul"); for (const line of demo.annotation || []) list.append(el("li", "", line.replace(/^Researcher annotation \(not model output\): /, "")));
    notes.append(list, el("p", "demo-limitation", `Limitation: ${demo.limitation}`));
    host.append(notes);
    if (demo.selection) {
      const attempts = demo.selection.attempts.map((a) => `${a.dataset} ${a.sample}: ${a.correct === true ? "correct" : a.correct === false ? "incorrect" : "evaluated (outcome for evaluators)"}`);
      host.append(el("p", "muted", `Candidate two-worker runs recorded (one attempt each): ${attempts.join("; ") || "evaluation outcomes are visible to evaluators"}.`));
    }
    const kinds = Object.keys(demo.comparisons);
    if (!kinds.length) { host.append(el("p", "muted", "No recordings are available for this demonstration yet.")); return; }
    const tabs = el("div", "demo-kinds");
    for (const kind of kinds) {
      const c = demo.comparisons[kind];
      const button = el("button", "bench-domain", c.label); button.type = "button"; button.dataset.kind = kind;
      button.setAttribute("aria-pressed", String(kind === D.kind)); button.onclick = () => select(demo.id, {kind});
      tabs.append(button);
    }
    host.append(tabs);
    const comparison = demo.comparisons[D.kind];
    host.append(el("p", `demo-type ${comparison.comparison_type}`,
      `${comparison.comparison_type === "fixed_workload" ? "Fixed-workload comparison" : "Natural adaptive comparison"} · evidence: ${comparison.evidence}. ${comparison.note || ""}`));
    const table = el("table", "bench-table demo-methods");
    const head2 = el("tr");
    for (const name of ["Compare", "Methodology", "Recorded runs", "Mean answer-ready s", "Tool calls", "Overlap", "Speculation", "Open replay"]) head2.append(el("th", "", name));
    table.append(el("thead")); table.tHead.append(head2);
    const body = el("tbody");
    const standard = Object.keys(D.manifest.methods);
    const keys = [...new Set([...Object.keys(comparison.recorded), ...(comparison.methods || [])])];
    for (const key of keys) {
      const recorded = comparison.recorded[key];
      const tr = el("tr"); tr.dataset.method = key;
      const box = el("input"); box.type = "checkbox"; box.disabled = !recorded; box.checked = D.compare.includes(key);
      box.onchange = () => { D.compare = box.checked ? [...D.compare, key] : D.compare.filter((m) => m !== key); renderCompareButton(); };
      const first = recorded?.runs?.[0];
      const open = el("button", "quiet", recorded ? "Replay" : "Not recorded"); open.type = "button"; open.disabled = !recorded;
      if (recorded) open.onclick = () => openReplay(first.run_id);
      const cells = [box, methodLabel(key), recorded ? `${recorded.trials}${comparison.fastest_measured === key ? " · fastest measured" : ""}` : "—",
        recorded ? fmt(recorded.answer_ready_mean, 3) + (recorded.answer_ready_sd ? ` ± ${fmt(recorded.answer_ready_sd, 3)}` : "") : "—",
        first ? first.physical_tool_calls : "—", first ? first.overlapping_tool_pairs : "—",
        first ? `${first.speculative?.SPECULATIVE_TASK_ADMITTED || 0} started · ${first.speculative?.SPECULATIVE_RESULT_ADOPTED || 0} adopted · ${first.speculative?.SPECULATIVE_TASK_CANCEL_REQUESTED || 0} cancelled` : "—", open];
      for (const value of cells) { const td = el("td"); if (value instanceof Node) td.append(value); else td.textContent = String(value); tr.append(td); }
      if (!recorded && standard.includes(key)) tr.classList.add("unrecorded");
      body.append(tr);
    }
    table.append(body); host.append(table);
    const actions = el("div", "demo-actions");
    const compare = el("button", "", "Compare selected side by side"); compare.type = "button"; compare.id = "demo-compare-button";
    compare.onclick = () => { renderCompare(); $("#demo-compare").scrollIntoView({behavior: "smooth", block: "start"}); };
    const modes = el("div", "segmented");
    for (const [mode, label] of [["replay", "Recorded replay"], ["live", "Live investigation"]]) {
      const b = el("button", "", label); b.type = "button"; b.setAttribute("aria-checked", String(D.mode === mode)); b.role = "radio";
      b.onclick = () => { D.mode = mode; renderDemo(); };
      modes.append(b);
    }
    actions.append(compare, modes); host.append(actions);
    renderCompareButton();
    if (D.mode === "live") {
      const method = D.compare.find((m) => standard.includes(m)) || "e5-further";
      const label = el("label", "dataset-command", "Live command (run in a terminal; the browser never executes it)");
      const area = el("textarea"); area.readOnly = true; area.rows = 2; area.id = "demo-live-command";
      const workerFlag = demo.id === 5 ? " --workers 2" : "";
      const kindFlag = Object.keys(demo.comparisons).length > 1 ? ` --kind ${D.kind}` : "";
      area.value = `bash scripts/demos/0${demo.id}_${demo.key.replace(/-/g, "_")}.sh --live --method ${method}${kindFlag}${workerFlag}`;
      label.append(area); host.append(label);
      host.append(el("p", "muted", `Live mode needs: ${(demo.services?.live || []).join(", ") || "no services (deterministic fixture)"}. A failed live run is kept and the recorded replay stays available.`));
    }
  }

  function renderCompareButton() {
    const button = $("#demo-compare-button"); if (!button) return;
    button.disabled = D.compare.length < 2;
    button.textContent = D.compare.length < 2 ? "Select two or more recorded methodologies to compare" : `Compare ${D.compare.length} methodologies side by side`;
  }

  async function openReplay(runId) {
    const select = $("#run-select");
    if (![...select.options].some((o) => o.value === runId)) await refreshRunList().catch(() => {});
    state.pendingRun = null; select.value = runId;
    await loadRun(runId);
    if (state.runId === runId) { setReplayIndex(0); toggleReplay(); }
    document.querySelector("#answer-strip")?.scrollIntoView({behavior: "smooth", block: "start"});
  }

  async function renderCompare() {
    const demo = D.demo; const comparison = demo?.comparisons[D.kind];
    const host = $("#demo-compare"); host.replaceChildren();
    if (!comparison || D.compare.length < 2) return;
    const runs = D.compare.map((m) => ({method: m, run: comparison.recorded[m]?.runs?.[0]})).filter((x) => x.run);
    const token = ++D.token;
    host.append(el("p", "muted", "Loading recorded timelines…"));
    let data;
    try {
      data = await (await api(`/api/demos/timelines?runs=${encodeURIComponent(runs.map((x) => x.run.run_id).join(","))}`, {evaluator: true})).json();
    } catch (error) { if (token === D.token) host.replaceChildren(el("p", "muted", error.message)); return; }
    if (token !== D.token) return;
    D.timelines = data.timelines;
    host.replaceChildren();
    const fixed = comparison.comparison_type === "fixed_workload";
    const banner = el("p", `demo-type ${comparison.comparison_type}`, fixed
      ? `Fixed-workload comparison (${comparison.evidence}): identical declared actions, inputs and required results; only execution differs.`
      : `Natural adaptive comparison (${comparison.evidence}): the model may take different trajectories, so latency differences are not pure scheduler effects.`);
    host.append(el("h3", "", `${demo.title} — side by side`), banner);
    const scale = Math.max(...data.timelines.map((t) => t.duration || 0), 0.001);
    const grid = el("div", "demo-columns");
    const base = data.timelines[0];
    data.timelines.forEach((timeline, index) => {
      const method = runs[index].method;
      const column = el("section", "demo-column"); column.dataset.run = timeline.run_id;
      column.append(el("h4", "", methodLabel(method)), el("p", "muted", `${timeline.run_id} · ${comparison.evidence}`));
      const facts = el("dl", "bench-facts");
      const speedup = fixed && index > 0 && timeline.answer_ready_seconds && base.answer_ready_seconds
        ? `${(base.answer_ready_seconds / timeline.answer_ready_seconds).toFixed(2)}× (${(100 * (base.answer_ready_seconds - timeline.answer_ready_seconds) / base.answer_ready_seconds).toFixed(1)}% vs ${methodLabel(runs[0].method)})`
        : fixed && index === 0 ? "baseline of this comparison" : "not computed (different trajectories)";
      for (const [k, v] of [
        ["Answer-ready", `${fmt(timeline.answer_ready_seconds, 3)} s`], ["Resource-drained", `${fmt(timeline.resource_drained_seconds, 3)} s`],
        ["Speed-up", speedup], ["Model requests", timeline.model_requests], ["Physical tool calls", timeline.physical_tool_calls],
        ["Overlapping tool pairs", timeline.overlapping_tool_pairs], ["Scheduler queue waiting", `${fmt(timeline.queue_wait_seconds, 3)} s`],
        ["Planning (Monte Carlo)", `${fmt(timeline.planning_seconds, 3)} s${timeline.planning?.length ? ` · ${timeline.planning.map((p) => `${p.purpose || "plan"}: ${p.rollouts} rollouts, ${p.backend}`).join("; ")}` : ""}`],
        ["Speculation", `${timeline.speculative?.SPECULATIVE_TASK_ADMITTED || 0} started · ${timeline.speculative?.SPECULATIVE_RESULT_ADOPTED || 0} adopted · ${timeline.speculative?.SPECULATIVE_TASK_CANCEL_REQUESTED || 0} cancelled`],
        ["Dependency-ready hand-offs", timeline.dependency_ready], ["Final answer", answerText(timeline.final_answer ?? "—")],
        ["Evaluation", evaluationText(timeline.evaluation, data.evaluator)],
      ]) facts.append(el("dt", "", k), el("dd", "", String(v)));
      column.append(facts, timelineSvg(timeline, scale));
      const open = el("button", "quiet", "Open this run in replay"); open.type = "button"; open.onclick = () => openReplay(timeline.run_id);
      column.append(open);
      grid.append(column);
    });
    host.append(grid, legend());
  }

  function evaluationText(evaluation, evaluator) {
    if (!evaluator) return "Shown to evaluators after completion";
    if (!evaluation) return "Not available";
    if (evaluation.evaluation) return `${evaluation.evaluation.correct ? "Correct" : "Incorrect"} (${evaluation.evaluation.rule}; reference ${answerText(evaluation.value)})`;
    const official = evaluation.official_evaluation;
    if (official) {
      const row = official.row || {};
      const verdict = ["hit", "exact_match", "correct", "score"].map((k) => row[k]).find((v) => typeof v === "boolean" || v === 0 || v === 1);
      return `${verdict === undefined ? "Official subset evaluation" : Number(verdict) ? "Correct" : "Incorrect"} · ${official.judge_model || "rule-based"} · reference ${answerText(evaluation.value)}`;
    }
    return evaluation.state || "Not available";
  }

  function timelineSvg(timeline, scale) {
    const lanes = [];
    const lane = (name) => { let i = lanes.indexOf(name); if (i < 0) { lanes.push(name); i = lanes.length - 1; } return i; };
    for (const m of timeline.model || []) lane(`model · ${m.agent}`);
    for (const t of timeline.tools || []) lane(`${t.tool.replace("_Tool", "").replaceAll("_", " ")}${t.agent && t.agent !== "worker_01" ? ` · ${t.agent}` : ""}`);
    if ((timeline.planning || []).length) lane("planning");
    const width = 560, labelW = 150, rowH = 18, top = 14;
    const height = top + lanes.length * rowH + 22;
    const x = (s) => labelW + (Math.max(0, s) / scale) * (width - labelW - 8);
    const svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`); svg.setAttribute("class", "demo-timeline"); svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Recorded execution timeline");
    const add = (tag, attrs, title) => { const n = document.createElementNS(SVG, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); if (title) { const t = document.createElementNS(SVG, "title"); t.textContent = title; n.append(t); } svg.append(n); return n; };
    lanes.forEach((name, i) => { const label = add("text", {x: 4, y: top + i * rowH + 12, class: "demo-lane"}); label.textContent = name; });
    const bar = (i, a, b, color, title, extra = {}) => add("rect", {x: x(a), y: top + i * rowH + 3, width: Math.max(1.5, x(b) - x(a)), height: rowH - 6, rx: 2, fill: color, ...extra}, title);
    for (const m of timeline.model || []) bar(lane(`model · ${m.agent}`), m.start, m.end, COLORS.model, `model request ${m.agent}: ${fmt(m.start, 3)}–${fmt(m.end, 3)} s`);
    for (const t of timeline.tools || []) {
      const i = lane(`${t.tool.replace("_Tool", "").replaceAll("_", " ")}${t.agent && t.agent !== "worker_01" ? ` · ${t.agent}` : ""}`);
      if (t.queue_wait > 0.002) bar(i, t.start - t.queue_wait, t.start, COLORS.queue, `queued ${fmt(t.queue_wait, 3)} s`);
      bar(i, t.start, t.end, t.speculative ? COLORS.speculative : COLORS.tool,
        `${t.tool}${t.action ? ` (${t.action})` : ""}${t.speculative ? " — speculative" : ""}: ${fmt(t.start, 3)}–${fmt(t.end, 3)} s`);
    }
    for (const p of timeline.planning || []) bar(lane("planning"), p.start, p.end, COLORS.planning, `planning (${p.purpose}): ${p.rollouts} rollouts, ${p.backend}`);
    const bottom = top + lanes.length * rowH;
    for (const m of timeline.markers || []) {
      const symbol = {PLAN_DEPENDENCY_READY: "▲", SPECULATIVE_RESULT_ADOPTED: "★", SPECULATIVE_TASK_CANCEL_REQUESTED: "✕", PLAN_OBSERVATION_COMMITTED: "│"}[m.kind];
      if (!symbol) continue;
      const t = add("text", {x: x(m.at) - 4, y: bottom + 12, class: `demo-marker ${m.kind.toLowerCase()}`}, `${m.kind.toLowerCase().replaceAll("_", " ")}${m.action ? ` (${m.action})` : ""} at ${fmt(m.at, 3)} s`);
      t.textContent = symbol;
    }
    if (timeline.answer_ready_at !== null && timeline.answer_ready_at !== undefined) {
      add("line", {x1: x(timeline.answer_ready_at), x2: x(timeline.answer_ready_at), y1: top, y2: bottom, class: "demo-answer-line"}, `answer ready at ${fmt(timeline.answer_ready_at, 3)} s`);
    }
    add("line", {x1: labelW, x2: width - 8, y1: bottom + 1, y2: bottom + 1, class: "demo-axis"});
    const end = add("text", {x: width - 8, y: height - 2, class: "demo-lane", "text-anchor": "end"}); end.textContent = `${fmt(scale, 2)} s (shared scale)`;
    return svg;
  }

  function legend() {
    const host = el("div", "demo-legend");
    for (const [label, color] of [["Model request", COLORS.model], ["Tool execution", COLORS.tool], ["Speculative tool", COLORS.speculative],
      ["Scheduler queue waiting", COLORS.queue], ["Planning", COLORS.planning]]) {
      const item = el("span"); const swatch = el("i"); swatch.style.background = color; item.append(swatch, document.createTextNode(label)); host.append(item);
    }
    host.append(el("span", "", "▲ dependency ready · │ observation committed · ★ speculative result adopted · ✕ speculative work cancelled · dashed line: answer ready"));
    return host;
  }

  function showSection(section) {
    D.section = section; D.demo = null; D.token += 1;
    renderNav();
    $("#demo-compare").replaceChildren();
    const host = $("#demo-body"); host.replaceChildren();
    if (section === "montecarlo") renderMonteCarlo(host); else renderSummary(host);
  }

  function renderMonteCarlo(host) {
    const mc = D.manifest.montecarlo; const reference = mc.reference;
    host.append(el("h3", "", "Multicore Monte Carlo plan evaluation"),
      el("p", "demo-type fixed_workload", `${reference.label} · ${reference.candidates} candidate plans × ${reference.rollouts_per_candidate.toLocaleString()} rollouts = fixed 300,000-rollout workload per process count.`));
    const sets = [["Reference measurement", reference]];
    if (mc.fresh_verification) sets.push([`Fresh verification (${mc.fresh_verification.path})`, mc.fresh_verification]);
    for (const [title, data] of sets) {
      host.append(el("h4", "", title));
      const table = el("table", "bench-table");
      const head = el("tr"); for (const h of ["Processes", "Mode", "Rollouts", "Wall s (mean ± sd)", "Speed-up vs in-process", "Efficiency", "Cold start s", "Identical estimates"]) head.append(el("th", "", h));
      table.append(el("thead")); table.tHead.append(head);
      const body = el("tbody");
      for (const row of data.rows) {
        const tr = el("tr");
        for (const v of [row.processes, row.mode, row.rollouts_total?.toLocaleString(), `${fmt(row.wall_mean, 3)} ± ${fmt(row.wall_sd, 3)}`,
          `${fmt(row.speedup_vs_in_process, 2)}×`, row.efficiency === null || row.efficiency === undefined ? "—" : `${(row.efficiency * 100).toFixed(0)}%`,
          fmt(row.cold_start_seconds, 3), row.identical_estimates ? "yes" : "no"]) tr.append(el("td", "", String(v)));
        body.append(tr);
      }
      table.append(body); host.append(table, scalingChart(data.rows));
    }
    host.append(el("p", "muted", "Speed-up is relative to in-process evaluation of the same fixed workload; the selected candidate and every estimate are identical across process counts. This is CPU-bound SYNTHETIC evaluation, separate from the investigations above."));
  }

  function scalingChart(rows) {
    const width = 420, height = 170, pad = 34;
    const data = rows.filter((r) => r.processes > 0);
    const maxP = Math.max(...data.map((r) => r.processes)); const maxS = Math.max(maxP, ...data.map((r) => r.speedup_vs_in_process || 0));
    const svg = document.createElementNS(SVG, "svg"); svg.setAttribute("viewBox", `0 0 ${width} ${height}`); svg.setAttribute("class", "demo-scaling");
    svg.setAttribute("role", "img"); svg.setAttribute("aria-label", "Measured speed-up versus CPU processes");
    const x = (p) => pad + (p / maxP) * (width - pad - 10); const y = (s) => height - pad + 6 - (s / maxS) * (height - pad - 16);
    const add = (tag, attrs, text) => { const n = document.createElementNS(SVG, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); if (text) n.textContent = text; svg.append(n); return n; };
    add("line", {x1: x(0), y1: y(0), x2: x(maxP), y2: y(maxP), class: "demo-ideal"});
    add("polyline", {points: data.map((r) => `${x(r.processes)},${y(r.speedup_vs_in_process)}`).join(" "), class: "demo-speedup"});
    for (const r of data) {
      add("circle", {cx: x(r.processes), cy: y(r.speedup_vs_in_process), r: 4, class: "demo-point"});
      add("text", {x: x(r.processes), y: y(r.speedup_vs_in_process) - 8, class: "demo-lane", "text-anchor": "middle"}, `${fmt(r.speedup_vs_in_process, 1)}×`);
      add("text", {x: x(r.processes), y: height - 12, class: "demo-lane", "text-anchor": "middle"}, String(r.processes));
    }
    add("text", {x: width / 2, y: height - 1, class: "demo-lane", "text-anchor": "middle"}, "CPU processes (dashed: ideal linear)");
    return svg;
  }

  function renderSummary(host) {
    host.append(el("h3", "", "Performance summary"),
      el("p", "muted", "Separate experiments with different workloads; their speed-ups must not be combined into one overall figure."));
    const table = el("table", "bench-table");
    const head = el("tr"); for (const h of ["Contribution", "Recorded result", "Evidence", "Source"]) head.append(el("th", "", h));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    for (const r of D.manifest.historical_results) { const tr = el("tr"); for (const v of [r.contribution, r.result, r.evidence, r.source]) tr.append(el("td", "", v)); body.append(tr); }
    table.append(body); host.append(table);
    host.append(el("h4", "", "This demonstration set (recorded here)"));
    const t2 = el("table", "bench-table");
    const h2 = el("tr"); for (const h of ["Demonstration", "Comparison", "Evidence", "Fastest measured methodology", "Mean answer-ready s by methodology"]) h2.append(el("th", "", h));
    t2.append(el("thead")); t2.tHead.append(h2);
    const b2 = el("tbody");
    for (const demo of D.manifest.demos) for (const [kind, c] of Object.entries(demo.comparisons)) {
      const tr = el("tr");
      const means = Object.entries(c.recorded).map(([m, v]) => `${methodLabel(m)}: ${fmt(v.answer_ready_mean, 3)}`).join(" · ");
      for (const v of [`${demo.id}. ${demo.title}`, c.label, c.evidence, c.fastest_measured ? methodLabel(c.fastest_measured) : "—", means]) tr.append(el("td", "", v));
      b2.append(tr);
    }
    t2.append(b2); host.append(t2);
    host.append(el("p", "demo-limitation", "Current limitation: the runtime executes declared parallel work efficiently, but the 226 natural Qwen benchmark investigations declared no action plans and started no speculative work; their only concurrency came from multiple workers. Configuration differences: " + (D.manifest.configuration_differences || []).join("; ") + "."));
  }

  function apply(params) {
    if (!D.manifest) { D.pending = params; return; }
    window.StudioAdvisor?.apply(params);
    if (params.section) return showSection(params.section);
    if (params.demo) select(params.demo, {kind: params.kind, compare: params.compare ? params.compare.split(",") : null, method: params.method});
    if (params.method && !params.compare) {
      const run = D.demo?.comparisons[D.kind]?.recorded[params.method]?.runs?.[0];
      if (run) openReplay(run.run_id);
    }
    $("#demo-panel").open = true;
  }

  window.StudioDemos = {load, apply, select, showSection, openReplay, state: D};
})();
