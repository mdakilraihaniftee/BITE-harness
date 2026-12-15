"use strict";
/*
 * Benchmark explorer, run history, multi-image evidence, search sources, and
 * task-aware labels for the Investigation Studio (shares app.js globals).
 *
 * Everything rendered here comes from recorded data: the frozen suite selection,
 * per-example states, public (label-free) previews, and the run's own events.
 * Reference values are shown only through the evaluator-only reference endpoint,
 * after the run is terminal and only at a replay position at/after the answer.
 * Every asynchronous request carries a token; a response for an earlier
 * selection is discarded so it can never overwrite the current one.
 */
(function () {
  const ID = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$/;
  const PAGE = 25;
  const BOX_LIMIT = 300;
  const GROUPS = [
    ["perception", "Grounded Perception", (b) => b.display_tier === "TABLE1" && b.research_domain === "perception"],
    ["search", "Visual Search and Deep Research", (b) => b.display_tier === "TABLE1" && b.research_domain === "search"],
    ["vqa", "General VQA and Hallucination", (b) => b.display_tier === "TABLE1" && b.research_domain === "vqa"],
    ["spatial", "Spatial Reasoning", (b) => b.display_tier === "TABLE1" && b.research_domain === "spatial"],
    ["extended", "Extended Benchmarks", (b) => b.display_tier === "EXTENDED" || b.display_tier === "SUBSET"],
    ["additional", "Additional Registered Datasets", (b) => b.display_tier === "INHERITED" || !b.display_tier],
  ];
  const TYPE_TEXT = {
    counting: "Counting", detection: "Detection", multi_category_grounding: "Multi-category grounding",
    visual_search: "Visual search", deep_research: "Deep research", multiple_choice: "Multiple choice",
    free_form: "Free-form VQA", yes_no: "Yes / no", multi_image_spatial: "Multi-image spatial",
    egocentric_spatial: "Egocentric spatial", numerical_spatial: "Numerical spatial",
  };
  const SEARCH_TOOLS = new Set(["Text_Search_Tool", "Image_Search_Tool", "Webpage_Visit_Tool"]);
  const B = {
    data: null, coverage: null, group: "perception", additionalPage: 0, dataset: null, examples: null, page: 0,
    row: null, tokens: {catalog: 0, examples: 0, preview: 0}, galleryRun: null, selectedImage: 0,
    show: {final: true, tool: true, reference: true}, history: {benchmark: "", domain: "", type: "", status: "", workers: "", scheduler: ""},
    compare: new Set(),
  };

  const text = (value) => (value === null || value === undefined ? "—" : String(value));
  const safeId = (value) => typeof value === "string" && ID.test(value);

  // ---- task-aware labels ------------------------------------------------------------
  function currentTask() {
    const event = state.events.find((item) => item.event_type === "TASK_RECEIVED" && item.payload?.dataset_task);
    return event ? event.payload.dataset_task : null;
  }
  function labels(task = currentTask()) {
    if (!task) return {current: "Coordinator's current estimate", short: "Current estimate", candidate: "Candidate"};
    const format = task.answer_format;
    if (format === "integer_count") return {current: "Current count", short: "Current count", candidate: "Count"};
    if (format === "bounding_boxes" || format === "category_labeled_boxes") return {current: "Current detection findings", short: "Current detections", candidate: "Detections"};
    if (task.domain === "search") return {current: "Current findings", short: "Current findings", candidate: "Finding"};
    if (task.domain === "spatial") return {current: "Current spatial hypothesis", short: "Current hypothesis", candidate: "Hypothesis"};
    if (format === "multiple_choice") return {current: "Current selected option", short: "Current option", candidate: "Option"};
    if (format === "yes_no") return {current: "Current yes/no answer", short: "Current answer", candidate: "Answer"};
    return {current: "Current answer", short: "Current answer", candidate: "Answer"};
  }

  // ---- explorer ---------------------------------------------------------------------
  async function loadCatalog() {
    const token = ++B.tokens.catalog;
    try {
      const [catalog, coverage] = await Promise.all([
        api("/api/benchmarks").then((r) => r.json()), api("/api/coverage").then((r) => r.json())]);
      if (token !== B.tokens.catalog) return;
      B.data = catalog; B.coverage = coverage;
      renderExplorer();
    } catch (error) {
      if (token === B.tokens.catalog) $("#bench-coverage").textContent = `Benchmark catalog unavailable: ${error.message}`;
    }
  }

  function coverageText() {
    const c = B.coverage;
    if (!c?.suite) return "No frozen benchmark suite in this runs directory · catalog only";
    const t = c.tiers || {};
    const sum = (key) => Object.values(t).reduce((n, tier) => n + (tier[key] || 0), 0);
    return `Suite ${c.suite.suite_id} · Table 1 benchmarks ${c.table1_supported}/22 · selected ${sum("selected")} · `
      + `prepared ${sum("prepared")} · completed ${sum("completed_examples")} · evaluated benchmarks ${sum("evaluated_benchmarks")}`
      + ` · blocked ${sum("blocked_examples")} · ${c.registered_datasets} registered datasets`;
  }

  function renderExplorer() {
    if (!B.data) return;
    $("#bench-coverage").textContent = coverageText();
    const nav = $("#bench-domains"); nav.replaceChildren();
    for (const [key, label, match] of GROUPS) {
      const items = B.data.benchmarks.filter(match);
      const button = el("button", "bench-domain", `${label} (${items.length})`);
      button.type = "button"; button.setAttribute("aria-pressed", String(B.group === key));
      button.addEventListener("click", () => { B.group = key; B.additionalPage = 0; renderExplorer(); });
      nav.append(button);
    }
    const [, , match] = GROUPS.find(([key]) => key === B.group);
    let items = B.data.benchmarks.filter(match);
    const list = $("#bench-list"); list.replaceChildren();
    if (B.group === "additional") {
      const pages = Math.max(1, Math.ceil(items.length / 30));
      B.additionalPage = Math.min(B.additionalPage, pages - 1);
      list.append(pager(B.additionalPage, pages, (page) => { B.additionalPage = page; renderExplorer(); }, items.length, "datasets"));
      items = items.slice(B.additionalPage * 30, B.additionalPage * 30 + 30);
    }
    for (const item of items) list.append(benchmarkCard(item));
  }

  function benchmarkCard(item) {
    const card = el("button", "bench-card"); card.type = "button";
    card.dataset.dataset = item.dataset_id;
    card.setAttribute("aria-pressed", String(item.dataset_id === B.dataset));
    const states = Object.entries(item.example_states || {}).map(([k, v]) => `${v} ${k.toLowerCase().replaceAll("_", " ")}`).join(", ");
    card.append(
      el("strong", "", item.display_name || item.dataset_id),
      el("code", "", item.dataset_id),
      el("span", "muted", `${TYPE_TEXT[item.task_type] || item.task_type} · ${item.split || "split n/a"}`),
      el("span", "bench-counts", item.in_suite
        ? `${item.selected_example_count} prepared · ${item.completed_example_count} completed · ${item.evaluation_status.toLowerCase().replaceAll("_", " ")}`
        : `Not in suite · ${item.availability || item.local_data_status}`),
    );
    if (states) card.title = states;
    card.dataset.availability = item.availability || "";
    card.addEventListener("click", () => selectBenchmark(item.dataset_id));
    return card;
  }

  function pager(page, pages, go, total, noun) {
    const host = el("div", "bench-pager");
    const prev = el("button", "quiet", "‹ Previous"); prev.type = "button"; prev.disabled = page <= 0; prev.onclick = () => go(page - 1);
    const next = el("button", "quiet", "Next ›"); next.type = "button"; next.disabled = page >= pages - 1; next.onclick = () => go(page + 1);
    host.append(prev, el("span", "muted", `Page ${page + 1} of ${pages} · ${total} ${noun}`), next);
    return host;
  }

  async function selectBenchmark(dataset) {
    if (!safeId(dataset)) return;
    B.dataset = dataset; B.examples = null; B.row = null; B.page = 0;
    B.tokens.preview += 1;
    for (const card of $$(".bench-card")) card.setAttribute("aria-pressed", String(card.dataset.dataset === dataset));
    const detail = $("#bench-detail"); detail.classList.remove("hidden");
    $("#bench-preview").classList.add("hidden"); $("#bench-preview").replaceChildren();
    renderMeta();
    $("#bench-examples").replaceChildren(el("p", "muted", "Loading prepared examples…"));
    const token = ++B.tokens.examples;
    try {
      const result = await (await api(`/api/benchmarks/${encodeURIComponent(dataset)}/examples`)).json();
      if (token !== B.tokens.examples || dataset !== B.dataset) return;
      B.examples = result;
      renderExamples();
    } catch (error) {
      if (token === B.tokens.examples && dataset === B.dataset) $("#bench-examples").replaceChildren(el("p", "muted", error.message));
    }
  }

  function info() { return B.data?.benchmarks.find((b) => b.dataset_id === B.dataset) || null; }

  function renderMeta() {
    const item = info(); const host = $("#bench-meta"); host.replaceChildren();
    if (!item) return;
    host.append(el("h3", "", `${item.display_name} `), el("p", "muted", item.tier_label || ""));
    const rows = [
      ["Dataset identifier", item.dataset_id], ["Domain", item.domain_label], ["Task type", TYPE_TEXT[item.task_type] || item.task_type],
      ["Official split", item.split], ["Answer format", item.answer_format], ["Official metrics", item.official_metrics],
      ["Judge", item.judge_requirement], ["Required services", (item.service_dependencies || []).join(", ")],
      ["Eligible capabilities", [...(item.required_capabilities || []), ...(item.optional_capabilities || [])].join(", ") || "model only"],
      ["Data availability", item.availability || item.local_data_status], ["Source", item.source], ["License", item.license_information],
    ];
    const list = el("dl", "bench-facts");
    for (const [k, v] of rows) if (v !== null && v !== undefined && v !== "") list.append(el("dt", "", k), el("dd", "", String(v)));
    host.append(list);
  }

  function renderExamples() {
    const host = $("#bench-examples"); host.replaceChildren();
    const result = B.examples;
    if (!result?.in_suite) {
      const form = el("form", "bench-pager");
      const label = el("label", "", "Local example row ");
      const row = el("input"); row.type = "number"; row.required = true; row.min = "0"; row.value = String(B.row ?? 0);
      const open = el("button", "quiet", "Preview example"); open.type = "submit";
      label.append(row); form.append(label, open);
      form.addEventListener("submit", (event) => { event.preventDefault(); previewExample(row.valueAsNumber); });
      host.append(form);
      return;
    }
    const facts = [result.selection_rule, `seed ${result.selection_seed}`];
    if (result.complete_group_count) facts.push(`${result.examples.length} questions in ${result.complete_group_count} complete evaluation groups`);
    if (result.subtypes_represented?.length) facts.push(`subtypes: ${result.subtypes_represented.join(", ")}`);
    if (result.subtypes_untested?.length) facts.push(`untested subtypes: ${result.subtypes_untested.length}`);
    if (result.multi_image_coverage) facts.push(result.multi_image_coverage);
    host.append(el("p", "muted", facts.filter(Boolean).join(" · ")));
    const pages = Math.max(1, Math.ceil(result.examples.length / PAGE));
    if (pages > 1) host.append(pager(B.page, pages, (page) => { B.page = page; renderExamples(); }, result.examples.length, "examples"));
    const table = el("table", "bench-table");
    const head = el("tr");
    for (const name of ["#", "Official ID", "Row", "Subtype", "Images", "State", "Recorded runs"]) head.append(el("th", "", name));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    result.examples.slice(B.page * PAGE, B.page * PAGE + PAGE).forEach((example, offset) => {
      const tr = el("tr"); tr.dataset.row = example.row_position;
      tr.classList.toggle("selected", example.row_position === B.row);
      const open = el("button", "quiet", String(B.page * PAGE + offset + 1)); open.type = "button";
      open.title = "Preview this example"; open.onclick = () => previewExample(example.row_position);
      const runs = el("td", "bench-runs");
      for (const run of example.runs) {
        const link = el("button", `run-link status-${run.status.toLowerCase()}`, `${run.status.toLowerCase()} · ${run.workers}w · ${run.scheduler}`);
        link.type = "button"; link.title = run.run_id; link.onclick = () => openRun(run.run_id);
        runs.append(link);
      }
      if (!example.runs.length) runs.append(el("span", "muted", "—"));
      const cells = [open, example.official_sample_id, example.row_position, example.subtype ?? "—",
        `${example.image_count}${example.added_for ? " (multi-image coverage)" : ""}`, example.state_label];
      for (const value of cells) { const td = el("td"); if (value instanceof Node) td.append(value); else td.textContent = text(value); tr.append(td); }
      tr.append(runs); body.append(tr);
    });
    table.append(body); host.append(table);
  }

  async function previewExample(row) {
    const dataset = B.dataset;
    if (!safeId(dataset) || !Number.isInteger(row) || row < 0) return;
    B.row = row;
    for (const tr of $$("#bench-examples tr[data-row]")) tr.classList.toggle("selected", Number(tr.dataset.row) === row);
    const token = ++B.tokens.preview;
    const host = $("#bench-preview"); host.classList.remove("hidden");
    host.replaceChildren(el("p", "muted", "Loading the public, label-free input…"));
    try {
      const result = await (await api(`/api/datasets/${encodeURIComponent(dataset)}/preview?row=${row}`)).json();
      if (token !== B.tokens.preview || dataset !== B.dataset || row !== B.row) return;
      renderPreview(result);
    } catch (error) {
      if (token === B.tokens.preview && dataset === B.dataset && row === B.row) host.replaceChildren(el("p", "muted", error.message));
    }
  }

  function renderPreview(result) {
    const host = $("#bench-preview"); host.replaceChildren();
    const task = result.task; const example = B.examples?.examples.find((e) => e.row_position === task.row_position);
    const rowPicker = $("#bench-examples input[type=number]");
    if (rowPicker && Number.isSafeInteger(result.rows)) rowPicker.max = String(result.rows - 1);
    host.append(el("h4", "", `${task.display_name || task.dataset} · official sample ${task.dataset_index}`));
    const facts = el("dl", "bench-facts");
    for (const [k, v] of [["Local row position", task.row_position], ["Task category", TYPE_TEXT[task.task_type] || task.task_type],
      ["Required answer format", task.answer_format], ["Input order", (task.interleaving || []).join(" → ")],
      ["Images", task.image_count], ["Preparation", (info()?.availability || "unknown")], ["Execution state", example?.state_label || "Not in suite"],
      ["Prompt identity", task.prompt_sha256?.slice(0, 16)], ["Ground truth", "Sealed — never shown before inference"]]) {
      facts.append(el("dt", "", k), el("dd", "", text(v)));
    }
    host.append(facts);
    const parts = el("div", "bench-parts");
    let number = 0;
    for (const part of result.parts) {
      if (part.type === "text") { parts.append(el("p", "bench-text", part.value)); continue; }
      number += 1;
      const figure = el("figure", "bench-image");
      if (part.value) { const img = el("img"); img.loading = "lazy"; img.src = part.value; img.alt = `Image ${number}`; figure.append(img); }
      else figure.append(el("p", "muted", "Remote image (materialized at run time)"));
      figure.append(el("figcaption", "", `Image ${number}`));
      parts.append(figure);
    }
    host.append(parts);
    const runs = el("div", "bench-recorded");
    runs.append(el("h5", "", "Recorded investigations"));
    if (!example?.runs?.length) runs.append(el("p", "muted", "Ready — not yet executed"));
    for (const run of example?.runs || []) {
      const button = el("button", "", `Open ${run.run_id} (${run.status.toLowerCase()}, ${run.workers} worker${run.workers === 1 ? "" : "s"}, ${run.scheduler})`);
      button.type = "button"; button.onclick = () => openRun(run.run_id); runs.append(button);
    }
    host.append(runs);
    const label = el("label", "dataset-command", "Launch command (copy into a terminal; the browser never runs it)");
    const input = el("textarea"); input.readOnly = true; input.rows = 3; input.id = "bench-command";
    input.value = launchCommand(task.dataset, task.row_position);
    label.append(input); host.append(label);
  }

  function launchControls() {
    return {
      workers: $("#bench-workers").value, scheduler: $("#bench-scheduler").value, profile: $("#bench-profile").value,
      memory: $("#bench-memory").checked ? "on" : "off", peer: $("#bench-peer").checked ? "on" : "off",
      estimates: $("#bench-estimates").checked ? "on" : "off",
    };
  }

  function launchCommand(dataset, row) {
    const known = B.data?.benchmarks.some((b) => b.dataset_id === dataset);
    if (!known || !safeId(dataset) || !Number.isInteger(row) || row < 0) return "# Unknown dataset or row; no command generated.";
    const c = launchControls();
    if (!/^[1-4]$/.test(c.workers) || !/^(off|e[0-5])$/.test(c.scheduler) || !/^(baseline|optimized|further)$/.test(c.profile)) {
      return "# Invalid launch options; no command generated.";
    }
    const suite = B.data?.suite;
    const env = [`STUDIO_NUM_AGENTS=${c.workers}`, `STUDIO_TOOL_SCHEDULER=${c.scheduler}`,
      `STUDIO_WORKER_MEMORY=${c.memory}`, `STUDIO_PEER_COMMUNICATION=${c.peer}`, `STUDIO_ESTIMATE_UPDATES=${c.estimates}`];
    if (/^e[3-5]$/.test(c.scheduler)) env.push(`STUDIO_PERFORMANCE_PROFILE=${c.profile}`);
    const profile = suite?.run_config?.agent_config;
    if (typeof profile === "string" && /^[A-Za-z0-9_./-]+$/.test(profile)) env.push(`STUDIO_AGENT_CONFIG=${profile}`);
    if (typeof suite?.runs_dir === "string" && /^[A-Za-z0-9_./-]+$/.test(suite.runs_dir)) env.push(`STUDIO_RUNS_DIR=${suite.runs_dir}`);
    return `${env.join(" ")} \\\n  ./scripts/run_studio_dataset_task.sh ${dataset} ${row}`;
  }

  function openRun(runId) {
    if (!safeId(runId)) return;
    const select = $("#run-select");
    if (![...select.options].some((o) => o.value === runId)) refreshRunList().catch(() => {});
    state.pendingRun = null; select.value = runId; loadRun(runId);
    document.querySelector("#answer-strip")?.scrollIntoView({behavior: "smooth", block: "start"});
  }

  // ---- run history and comparison --------------------------------------------------
  function historyRows() {
    const f = B.history;
    return (state.runs || []).filter((run) => {
      const task = run.dataset_task || {};
      const scheduler = run.effective_config?.tool_scheduler?.policy || "off";
      return (!f.benchmark || task.dataset === f.benchmark) && (!f.domain || task.domain === f.domain)
        && (!f.type || task.task_type === f.type) && (!f.status || run.status === f.status)
        && (!f.workers || String(run.worker_count) === f.workers) && (!f.scheduler || scheduler === f.scheduler);
    });
  }

  function renderHistory() {
    const panel = $("#run-history"); if (!panel || !panel.open) return;
    const runs = state.runs || [];
    const signature = JSON.stringify([runs.map((r) => [r.run_id, r.status]), B.history, [...B.compare]]);
    if (panel.dataset.signature === signature) return;
    panel.dataset.signature = signature;
    const options = (key, values) => {
      const select = $(`#hist-${key}`); const current = B.history[key];
      select.replaceChildren(new Option("All", ""));
      for (const value of [...new Set(values.filter((v) => v !== undefined && v !== null && v !== ""))].sort()) select.append(new Option(String(value), String(value)));
      select.value = current;
    };
    options("benchmark", runs.map((r) => r.dataset_task?.dataset)); options("domain", runs.map((r) => r.dataset_task?.domain));
    options("type", runs.map((r) => r.dataset_task?.task_type)); options("status", runs.map((r) => r.status));
    options("workers", runs.map((r) => r.worker_count)); options("scheduler", runs.map((r) => r.effective_config?.tool_scheduler?.policy || "off"));
    const rows = historyRows();
    const host = $("#hist-table"); host.replaceChildren();
    const table = el("table", "bench-table");
    const head = el("tr");
    for (const name of ["Compare", "Run", "Benchmark", "Sample", "Status", "Workers", "Scheduler", "Answer-ready s", "Open"]) head.append(el("th", "", name));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    for (const run of rows.slice(0, 200)) {
      const task = run.dataset_task || {};
      const tr = el("tr");
      const box = el("input"); box.type = "checkbox"; box.checked = B.compare.has(run.run_id);
      box.onchange = () => { if (box.checked) B.compare.add(run.run_id); else B.compare.delete(run.run_id); renderHistory(); renderComparison(); };
      const open = el("button", "quiet", "Open"); open.type = "button"; open.onclick = () => openRun(run.run_id);
      for (const value of [box, run.run_id, task.display_name || task.dataset || "custom", task.dataset_index ?? "—", run.status, run.worker_count,
        run.effective_config?.tool_scheduler?.policy || "off", run.answer_ready_seconds?.toFixed?.(1) ?? "—", open]) {
        const td = el("td"); if (value instanceof Node) td.append(value); else td.textContent = text(value); tr.append(td);
      }
      body.append(tr);
    }
    table.append(body); host.append(el("p", "muted", `${rows.length} matching run(s)${rows.length > 200 ? " · showing the newest 200" : ""}`), table);
    renderComparison();
  }

  function renderComparison() {
    const host = $("#hist-compare"); if (!host) return;
    host.replaceChildren();
    const runs = (state.runs || []).filter((r) => B.compare.has(r.run_id));
    if (runs.length < 2) { host.append(el("p", "muted", "Select two or more runs to compare.")); return; }
    const datasets = new Set(runs.map((r) => r.dataset_task?.dataset));
    if (datasets.size !== 1) {
      host.append(el("p", "muted", "Only runs of the same benchmark are compared: different benchmarks use incompatible metrics."));
      return;
    }
    const table = el("table", "bench-table");
    const metrics = [
      ["Sample", (r) => r.dataset_task?.dataset_index], ["Final answer", (r) => r.final_answer], ["Status", (r) => r.status],
      ["Workers", (r) => r.worker_count], ["Scheduler", (r) => r.effective_config?.tool_scheduler?.policy || "off"],
      ["Answer-ready s", (r) => r.answer_ready_seconds?.toFixed?.(2)], ["Resource-drained s", (r) => r.resource_drained_seconds?.toFixed?.(2)],
      ["Model requests", (r) => r.usage?.model_requests], ["Tool calls", (r) => r.usage?.tool_calls],
      ["Plans proposed / valid", (r) => (r.plans ? `${r.plans.proposed} / ${r.plans.valid}` : "—")],
    ];
    const head = el("tr"); head.append(el("th", "", "Metric"));
    for (const run of runs) head.append(el("th", "", run.run_id));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    for (const [name, get] of metrics) {
      const tr = el("tr"); tr.append(el("td", "", name));
      for (const run of runs) tr.append(el("td", "", text(get(run))));
      body.append(tr);
    }
    table.append(body);
    host.append(table, el("p", "muted", "Evaluation outcomes are shown per run to authorized evaluators in the answer strip; different model trajectories mean latency differences are not pure scheduler effects."));
  }

  // ---- multi-image gallery ------------------------------------------------------------
  function toolDetections(alias) {
    const requests = new Map();
    const shapes = [];
    for (const event of visibleEvents()) {
      if (event.event_type === "TOOL_CALL_REQUESTED") {
        const input = (event.payload?.visual_inputs || []).find((item) => item.argument === "image_id");
        if (input) requests.set(event.payload.invocation_id, {registry: input.registry_id, width: input.width, height: input.height, tool: event.tool_name, eventId: event.event_id});
      } else if (event.event_type === "TOOL_CALL_COMPLETED" && event.tool_name === "Visual_Grounding_Tool") {
        const request = requests.get(event.payload?.invocation_id);
        const result = event.payload?.result;
        if (!request || request.registry !== alias || !result || !Array.isArray(result.pred_boxes)) continue;
        const width = result.orig_img_w || request.width; const height = result.orig_img_h || request.height;
        if (!width || !height) continue;
        result.pred_boxes.forEach((box, index) => {
          if (!Array.isArray(box) || box.length < 4) return;
          const scaled = [box[0] / width * 1000, box[1] / height * 1000, box[2] / width * 1000, box[3] / height * 1000];
          const bounds = Geo.clipBox(scaled, 1000, 1000);
          const score = Array.isArray(result.pred_scores) ? result.pred_scores[index] : null;
          if (bounds) shapes.push({bounds, label: `${result.prompt || "detection"}${typeof score === "number" ? ` ${(score * 100).toFixed(0)}%` : ""}`});
        });
      }
    }
    return shapes;
  }

  function imageEvidence(alias) {
    const rows = [];
    const completed = new Map();
    for (const event of visibleEvents()) if (event.event_type === "TOOL_CALL_COMPLETED" || event.event_type === "TOOL_CALL_FAILED") completed.set(event.payload?.invocation_id, event);
    for (const event of visibleEvents()) {
      if (event.event_type !== "TOOL_CALL_REQUESTED") continue;
      const inputs = event.payload?.visual_inputs || [];
      if (!inputs.some((item) => item.registry_id === alias)) continue;
      const done = completed.get(event.payload?.invocation_id);
      rows.push({event, done});
    }
    return rows;
  }

  function overlay(stage, boxes, kind, limit = BOX_LIMIT) {
    if (!boxes.length) return 0;
    const make = (tag) => document.createElementNS("http://www.w3.org/2000/svg", tag);
    const svg = make("svg");
    svg.setAttribute("viewBox", "0 0 1000 1000"); svg.setAttribute("preserveAspectRatio", "none"); svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", {prediction: "Final predicted boxes", reference: "Authorized reference boxes", tool: "Tool detections"}[kind]);
    svg.classList.add("dataset-overlay", kind);
    const shown = boxes.slice(0, limit);
    for (const {bounds: [x1, y1, x2, y2], label} of shown) {
      const rect = make("rect");
      for (const [key, value] of Object.entries({x: x1, y: y1, width: x2 - x1, height: y2 - y1})) rect.setAttribute(key, value);
      if (label) { const title = make("title"); title.textContent = label; rect.append(title); }
      svg.append(rect);
    }
    stage.append(svg);
    return shown.length;
  }

  // Artifact images survive blob-URL revocation (a reload of the same run): retry once.
  function bindArtifact(img, id, onFail = null) {
    let retried = false;
    const run = state.runId;
    const load = () => artifactUrl(id).then((url) => { if (img.isConnected && state.runId === run) img.src = url; }).catch(() => onFail?.());
    img.addEventListener("error", () => {
      if (retried || state.runId !== run) return;
      retried = true;
      const stale = state.artifactUrls.get(id);
      if (stale && img.src === stale) state.artifactUrls.delete(id);
      load();
    });
    load();
  }

  function renderGallery(task, final, reference) {
    const panel = $("#dataset-evidence"); const host = $("#dataset-images");
    panel.classList.toggle("hidden", !(task?.image_count > 0));
    if (!task?.image_count) { host.replaceChildren(); host.dataset.key = ""; return; }
    if (B.galleryRun !== state.runId) { B.galleryRun = state.runId; B.selectedImage = 0; }
    const event = visibleEvents().find((item) => item.event_type === "TASK_RECEIVED");
    const aliases = state.snapshot?.artifact_aliases || {};
    const available = new Set(event?.artifact_refs || []);
    const images = (task.images || []).map((image, index) => ({...image, number: index + 1, id: aliases[image.alias]}));
    const boxesFormat = task.answer_format === "bounding_boxes" || task.answer_format === "category_labeled_boxes" || task.task_type === "boxes";
    const prediction = boxesFormat && task.image_count === 1 ? detectionBoxes(final?.value) : [];
    const references = reference?.state === "AVAILABLE" && reference.provenance?.coordinate_frame === "normalized_xyxy_1000" ? detectionBoxes(reference.value) : [];
    const selected = images[Math.min(B.selectedImage, images.length - 1)];
    const tool = selected ? toolDetections(selected.alias) : [];
    const evidence = selected ? imageEvidence(selected.alias) : [];
    const key = JSON.stringify([state.runId, visibleCount(), B.selectedImage, B.show, prediction.length, references.length, [...available].length]);
    if (host.dataset.key === key) return;
    host.dataset.key = key; host.replaceChildren();
    // Toolbar: what each overlay is and how much of it is displayed.
    const bar = el("div", "gallery-toolbar");
    const toggle = (name, label, count) => {
      const wrap = el("label", "check"); const box = el("input"); box.type = "checkbox"; box.checked = B.show[name];
      box.dataset.layer = name; box.onchange = () => { B.show[name] = box.checked; host.dataset.key = ""; renderGallery(task, final, reference); };
      wrap.append(box, document.createTextNode(` ${label} (${count})`)); bar.append(wrap);
    };
    if (boxesFormat) toggle("final", "Final prediction", prediction.length);
    toggle("tool", "Tool detections on this image", tool.length);
    if (boxesFormat) toggle("reference", "Authorized reference", references.length);
    host.append(bar);
    // Ordered thumbnails with the original numbering.
    const thumbs = el("div", "gallery-thumbs");
    for (const image of images) {
      const button = el("button", "gallery-thumb"); button.type = "button";
      button.setAttribute("aria-pressed", String(image === selected)); button.title = `${image.alias}${image.width ? ` · ${image.width}×${image.height}` : ""}`;
      const img = el("img"); img.alt = `Image ${image.number}`; img.loading = "lazy";
      button.append(img, el("span", "", `Image ${image.number}`));
      button.onclick = () => { B.selectedImage = image.number - 1; host.dataset.key = ""; renderGallery(task, final, reference); };
      thumbs.append(button);
      if (image.id && available.has(image.id)) bindArtifact(img, image.id);
    }
    if (images.length > 1) host.append(thumbs);
    if (!selected) return;
    const figure = el("figure", "dataset-image gallery-detail");
    const box = el("div", "dataset-image-stage gallery-stage"); const inner = el("div", "gallery-inner");
    const img = el("img"); img.alt = `Image ${selected.number} (${selected.alias})`; inner.append(img); box.append(inner);
    const notes = [`Image ${selected.number} of ${images.length}`, selected.alias];
    if (selected.width) notes.push(`${selected.width}×${selected.height} px`);
    if (B.show.final && selected.number === 1 && prediction.length) notes.push(`final prediction ${overlay(inner, prediction, "prediction")} of ${prediction.length}`);
    if (B.show.tool && tool.length) notes.push(`tool detections ${overlay(inner, tool, "tool")} of ${tool.length}`);
    if (B.show.reference && reference?.provenance?.image_ref === selected.alias && references.length) notes.push(`reference ${overlay(inner, references, "reference")} of ${references.length}`);
    if (boxesFormat && task.image_count === 1 && final && !prediction.length) notes.push("final answer contains no boxes (an empty answer can be correct)");
    figure.append(box, el("figcaption", "muted", notes.join(" · ")));
    host.append(figure);
    enableStageZoom(box, inner);
    if (selected.id && available.has(selected.id)) bindArtifact(img, selected.id, () => figure.classList.add("unavailable"));
    else figure.append(el("p", "muted", "Local artifact unavailable for this image"));
    // Tool evidence recorded against exactly this original image.
    const list = el("ul", "gallery-evidence");
    for (const {event, done} of evidence) {
      const item = el("li");
      const link = el("button", "quiet", `${event.tool_name} · ${event.agent_id}`); link.type = "button";
      link.onclick = () => selectEvent(event.event_id);
      const args = Object.entries(event.payload?.arguments || {}).filter(([k]) => k !== "image_id").map(([k, v]) => `${k}=${JSON.stringify(v)}`).join(", ");
      item.append(link, el("span", "muted", ` ${args.slice(0, 160)} · ${done ? (done.payload?.ok === false || done.event_type === "TOOL_CALL_FAILED" ? "failed" : "completed") : "pending"}`));
      list.append(item);
    }
    host.append(el("h4", "", `Tool evidence on Image ${selected.number}`), evidence.length ? list : el("p", "muted", "No tool call inspected this image at the current replay position."));
  }

  // ---- search and webpage evidence -----------------------------------------------------
  function parseSources(value) {
    const raw = typeof value === "string" ? value : value?.text;
    if (typeof raw !== "string") return {sources: [], summary: null};
    const sources = [];
    const pattern = /^\s*(\d+)\.\s+(.+)\n\s+Source:\s+(\S+)\s+(https?:\/\/\S+)/gm;
    let match;
    while ((match = pattern.exec(raw)) && sources.length < 20) sources.push({rank: Number(match[1]), title: match[2].trim(), domain: match[3], url: match[4]});
    const summary = raw.includes("[Summary]") ? raw.split("[Summary]").slice(1).join("[Summary]").trim() : null;
    return {sources, summary};
  }

  function safeLink(url, label) {
    try {
      const parsed = new URL(url);
      if (parsed.protocol !== "https:" && parsed.protocol !== "http:") throw new Error("scheme");
      const link = el("a", "", label); link.href = parsed.href; link.target = "_blank"; link.rel = "noopener noreferrer nofollow";
      return link;
    } catch { return el("span", "", `${label} (invalid link withheld)`); }
  }

  function renderSearch() {
    const panel = $("#search-evidence"); if (!panel) return;
    const events = visibleEvents();
    const calls = events.filter((e) => e.event_type === "TOOL_CALL_REQUESTED" && SEARCH_TOOLS.has(e.tool_name));
    panel.classList.toggle("hidden", !calls.length);
    const key = JSON.stringify([state.runId, visibleCount(), calls.length]);
    if (panel.dataset.key === key) return;
    panel.dataset.key = key;
    const host = $("#search-list"); host.replaceChildren();
    const done = new Map(events.filter((e) => e.event_type === "TOOL_CALL_COMPLETED" || e.event_type === "TOOL_CALL_FAILED").map((e) => [e.payload?.invocation_id, e]));
    $("#search-meta").textContent = `${calls.length} recorded search/webpage call(s)`;
    for (const call of calls) {
      const item = el("article", "search-call");
      const args = call.payload?.arguments || {};
      const what = args.query ? `“${args.query}”` : Array.isArray(args.urls) ? args.urls.join(", ") : JSON.stringify(args);
      const head = el("button", "quiet", `${call.tool_name.replaceAll("_", " ")} · ${call.agent_id} · ${what}`); head.type = "button";
      head.onclick = () => selectEvent(call.event_id);
      item.append(head);
      const result = done.get(call.payload?.invocation_id);
      if (!result) { item.append(el("p", "muted", "Pending at this replay position.")); host.append(item); continue; }
      if (result.payload?.ok === false || result.event_type === "TOOL_CALL_FAILED") {
        item.append(el("p", "search-failed", `Failed or degraded: ${text(result.payload?.error?.message || result.payload?.error)}`));
        host.append(item); continue;
      }
      const pages = Array.isArray(result.payload?.canonical_result?.pages) ? result.payload.canonical_result.pages : null;
      if (pages) {
        // Webpage visits: the URLs actually fetched (agents pass webpage_url_N aliases).
        const list = el("ul", "search-sources");
        for (const page of pages.slice(0, 10)) {
          const li = el("li"); li.append(safeLink(String(page.url || ""), String(page.url || "unknown URL")));
          if (page.text) {
            const details = el("details", "search-summary");
            details.append(el("summary", "", "Extracted page content (untrusted, plain text; summarized by the auxiliary model)"),
              el("p", "", String(page.text).slice(0, 3000)));
            li.append(details);
          }
          list.append(li);
        }
        item.append(el("p", "muted", "Visited pages:"), list);
        host.append(item); continue;
      }
      const {sources, summary} = parseSources(result.payload?.canonical_result || result.payload?.result);
      if (sources.length) {
        const list = el("ol", "search-sources");
        for (const source of sources) {
          const li = el("li"); li.append(safeLink(source.url, source.title), el("span", "muted", ` · ${source.domain}`)); list.append(li);
        }
        item.append(el("p", "muted", "Retrieved sources (as returned by the search provider):"), list);
      } else if (Array.isArray(args.urls)) {
        const list = el("ul", "search-sources");
        for (const url of args.urls) { const li = el("li"); li.append(safeLink(url, url)); list.append(li); }
        item.append(el("p", "muted", "Visited pages:"), list);
      }
      const raw = typeof result.payload?.canonical_result?.text === "string" ? result.payload.canonical_result.text : null;
      if (summary) {
        const details = el("details", "search-summary");
        details.append(el("summary", "", "Auxiliary-model summary (model-generated, not a source)"), el("p", "", summary.slice(0, 3000)));
        item.append(details);
      } else if (raw && !sources.length) {
        const details = el("details", "search-summary");
        details.append(el("summary", "", "Extracted page content (untrusted, shown as plain text)"), el("p", "", raw.slice(0, 3000)));
        item.append(details);
      }
      host.append(item);
    }
  }

  function renderRun() {
    renderSearch();
    renderHistory();
    const label = labels();
    const cell = $("#est-cell .as-label"); if (cell && cell.textContent !== label.current) cell.textContent = label.current;
  }

  // ---- wiring -------------------------------------------------------------------------
  function setup() {
    const explorer = $("#bench-explorer");
    if (explorer) {
      explorer.addEventListener("toggle", () => { if (explorer.open && !B.data) loadCatalog(); });
      $("#bench-refresh")?.addEventListener("click", (event) => { event.preventDefault(); loadCatalog(); });
      $(".bench-launch")?.addEventListener("submit", (event) => event.preventDefault());
      for (const id of ["#bench-workers", "#bench-scheduler", "#bench-profile", "#bench-memory", "#bench-peer", "#bench-estimates"]) {
        $(id)?.addEventListener("change", () => {
          const command = $("#bench-command");
          if (command && B.dataset !== null && B.row !== null) command.value = launchCommand(B.dataset, B.row);
        });
      }
    }
    const history = $("#run-history");
    history?.addEventListener("toggle", () => { history.dataset.signature = ""; renderHistory(); });
    for (const key of ["benchmark", "domain", "type", "status", "workers", "scheduler"]) {
      $(`#hist-${key}`)?.addEventListener("change", (event) => { B.history[key] = event.target.value; renderHistory(); });
    }
  }

  window.StudioBenchmarks = {
    setup, loadCatalog, renderGallery, renderRun, labels, launchCommand, parseSources, selection: () => ({dataset: B.dataset, row: B.row}),
    selectBenchmark, previewExample, state: B,
  };
  window.StudioTaskLabels = {labels};
})();
