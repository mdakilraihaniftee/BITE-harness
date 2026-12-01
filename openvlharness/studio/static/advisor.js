"use strict";
/*
 * Advisor View: a focused, animated presentation of the advisor demonstrations (shares app.js globals).
 *
 * Execution flow (default tab): an event-driven agent framework (advisor-flow.js) replays the
 * recorded run — coordinator, workers, model interface, PARSEC-VL execution layer and tools —
 * with signals for every recorded request, dispatch, observation and message. Performance
 * comparison tab: shared-scale timelines and measured results. One replay clock drives both tabs,
 * the evidence drawer, the findings and the answers. Explanations are computed from the records
 * and labelled as researcher explanations. Replay never shows events after the cursor, and
 * evaluation outcomes appear only for evaluator sessions at the end of the recording.
 * The full Studio stays available as the Technical View.
 */
(function () {
  const SVG = "http://www.w3.org/2000/svg";
  const A = {manifest: null, item: null, kind: null, methods: [], focus: 1, data: null, t: 0, p: 0, playing: false, speed: 1,
    pacing: "presentation", tab: "flow", mode: "replay", view: "advisor", token: 0, selectedTool: null, selectedNode: null,
    zoom: false, urls: new Map(), live: null, liveTimer: null, clock: null, framework: null, arrivals: new Map(),
    sessions: null, liveDone: new Map()};

  const ITEMS = [
    {key: "dependency", demo: 1, nav: "1 · Dependency-aware execution", title: "Dependency-aware parallel execution",
      objective: "Independent visual operations run at the same time; each dependent operation waits only for its own inputs."},
    {key: "speculation", demo: 4, nav: "2 · Planning & speculation", title: "Planning and speculation",
      objective: "Candidate plans are scored with Monte Carlo rollouts; a fallback branch can start early and is adopted only if needed."},
    {key: "montecarlo", section: "montecarlo", nav: "3 · Multicore Monte Carlo", title: "Multicore Monte Carlo plan evaluation",
      objective: "A fixed Monte Carlo plan-evaluation workload is spread over CPU processes with identical results."},
    {key: "spatial", demo: 3, nav: "4 · Multi-image spatial reasoning", title: "Multi-image spatial reasoning",
      objective: "Camera poses, depth, per-image grounding and sandboxed computation combine to answer a 3D question."},
    {key: "multiagent", demo: 5, nav: "5 · Multi-agent resources", title: "Multi-agent resource management",
      objective: "A coordinator runs workers that share one GPU grounding service; the scheduler queues their requests."},
  ];
  const EXTRA = [{key: "search", demo: 2, extra: true, nav: "Visual search", title: "Visual search and research",
    objective: "A visual clue in the image starts a chain of dependent web searches."}];
  // Live comparison sessions (scripts/demos/live_compare.sh): one example run now with a chosen methodology and
  // with the original runtime (Raw, OFF). Nothing in a session is pre-recorded.
  const SESSION_ITEM = {key: "live-compare", session: true, nav: "● Live vs original", title: "Live comparison with the original runtime",
    objective: "This example runs now, twice: once with the chosen methodology and once with the original runtime (Raw, OFF), on the same inputs, model, tools and number of workers."};
  const SESSION_COMMAND = "bash scripts/demos/live_compare.sh --dataset CountQA --example 211 --method e5-further --workers 2";
  const KIND_LABELS = {fixed: "Fixed workload", adaptive: "Natural Qwen run",
    adopt: "A · alternative needed", negative: "B · not needed (control)",
    countqa0211: "CountQA · shared SAM3", spar974: "SparBench · 3 views"};
  const METHOD_LABELS = {raw: "Raw", sequential: "Sequential (E0)", parallel: "Parallel FIFO (E1)", "critical-path": "Critical Path (E2)",
    planning: "Planning (E3)", "fixed-speculation": "Fixed Speculation (E4)", "e5-baseline": "Original PARSEC-VL (E5 baseline)",
    "e5-optimized": "Optimized PARSEC-VL (E5 optimized)", "e5-further": "Further PARSEC-VL (E5 further)",
    "e5-further-1w": "Further E5 · 1 worker", "e5-further-2w": "Further E5 · 2 workers",
    "e5-further-2w-reused": "Further E5 · 2 workers (earlier benchmark run)", "e5-further-reused": "Further E5 (earlier benchmark run)",
    "raw-reused": "Raw (earlier benchmark run)", "fixed-speculation-reused": "Fixed Speculation E4 (earlier benchmark run)",
    "e5-optimized-reused": "Optimized E5 (earlier benchmark run)"};
  const SCHEDULER = {raw: "Bypassed: Raw runs each tool call directly, one per model turn", sequential: "Sequential dispatch (E0)",
    parallel: "Parallel FIFO dispatch (E1)", "critical-path": "Critical-path dispatch (E2)", planning: "Plan dispatch, no speculation (E3)",
    "fixed-speculation": "Fixed speculation (E4)", "e5-baseline": "Selective speculation (E5 baseline)",
    "e5-optimized": "Selective speculation (E5 optimized)", "e5-further": "Dependency-ready dispatch (E5 further)"};
  const SCHEDULER_SHORT = {sequential: "E0 sequential", parallel: "E1 parallel FIFO", "critical-path": "E2 critical path",
    planning: "E3 plan dispatch", "fixed-speculation": "E4 fixed speculation", "e5-baseline": "E5 baseline",
    "e5-optimized": "E5 optimized", "e5-further": "E5 further"};
  const EVIDENCE = {"CONTROLLED PLAN + REAL TOOLS": "CONTROLLED PLAN + REAL TOOLS", FIXTURE: "FIXTURE — scripted investigation",
    REAL: "REAL — natural model investigation", LIVE: "LIVE — executed now, not pre-recorded", "REAL (explicitly prompted to declare a plan)": "REAL — explicitly prompted model plan"};
  const COLORS = {model: "var(--adv-model)", tool: "var(--adv-tool)", speculative: "var(--adv-spec)", queue: "var(--adv-queue)", planning: "var(--adv-plan)"};

  const label = (key) => (A.demo?.session && key === "raw" ? "Original (Raw · OFF)" : METHOD_LABELS[key] || key);
  const base = (key) => key.replace(/-(1w|2w|reused|2w-reused)$/, "").replace(/-2w$/, "");
  const ms = (s) => (typeof s !== "number" || !Number.isFinite(s) ? "—" : s < 1 ? `${Math.round(s * 1000)} ms` : s < 10 ? `${s.toFixed(2)} s` : `${s.toFixed(1)} s`);
  const secs = (s, d = 2) => (typeof s === "number" && Number.isFinite(s) ? `${s.toFixed(d)} s` : "—");
  const agentName = (a) => (/^worker_(\d+)$/.test(a || "") ? `Worker ${Number(a.split("_")[1])}` : a === "coordinator" ? "Coordinator" : a || "agent");
  const svgNode = (tag, attrs = {}, text = null) => {
    const n = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text !== null) n.textContent = text;
    return n;
  };
  const titled = (node, text) => { node.append(svgNode("title", {}, text)); return node; };

  // ---- entry points (called from demos.js / app.js) ---------------------------------
  function setManifest(manifest) {
    A.manifest = manifest;
    $("#view-switch")?.classList.remove("hidden");
    if (!A.item) select(ITEMS[0].key);
    setView(A.view);
  }

  function apply(params) {
    if (params.view === "technical" || params.view === "advisor") A.view = params.view;
    if (params.tab === "flow" || params.tab === "performance") A.tab = params.tab;
    if (!A.manifest) return;
    const autoplay = params.play === "1" || params.play === "true";
    if (params.session) selectSession(params.session, {live: params.mode === "live"});
    else if (params.section === "montecarlo") select("montecarlo");
    else if (params.section === "summary") { A.view = "technical"; }
    else if (params.demo) {
      const item = [...ITEMS, ...EXTRA].find((i) => i.demo === Number(params.demo));
      if (item) {
        const compare = params.compare ? params.compare.split(",") : params.method ? [params.method] : null;
        select(item.key, {kind: params.kind || null, compare, autoplay});
      }
    }
    setView(A.view);
  }

  function setView(view) {
    A.view = view;
    const advisor = view === "advisor" && Boolean(A.manifest);
    document.body.classList.toggle("advisor-mode", advisor);
    $("#advisor-view")?.classList.toggle("hidden", !advisor);
    for (const b of document.querySelectorAll("#view-switch button")) b.setAttribute("aria-checked", String(b.dataset.view === (advisor ? "advisor" : "technical")));
    if (!advisor) stopPlayback();
  }

  // ---- selection -------------------------------------------------------------------------
  function select(key, {kind = null, compare = null, autoplay = false} = {}) {
    if (key === SESSION_ITEM.key) { selectSession(null); return; }
    const item = [...ITEMS, ...EXTRA].find((i) => i.key === key);
    if (!item || !A.manifest) return;
    stopPlayback(); stopLive();
    A.item = item; A.token += 1; A.data = null; A.selectedTool = null; A.selectedNode = null; A.zoom = false;
    A.clock = null; A.flow = null; A.t = 0; A.p = 0; A.autoplay = autoplay; A.mode = "replay";
    const demo = item.demo ? A.manifest.demos.find((d) => d.id === item.demo) : null;
    A.demo = demo;
    if (demo) {
      const kinds = Object.keys(demo.comparisons);
      A.kind = kind && demo.comparisons[kind] ? kind : kinds[0];
      const comparison = demo.comparisons[A.kind];
      const recorded = Object.keys(comparison.recorded);
      let methods = (compare || comparison.default || []).filter((m) => recorded.includes(m));
      if (methods.length === 1) {  // one requested methodology: show it within the default comparison
        const only = methods[0]; const defaults = (comparison.default || []).filter((m) => recorded.includes(m));
        if (defaults.includes(only)) methods = defaults;
        else if (["raw", "sequential"].includes(only)) methods = [only, defaults.at(-1)].filter(Boolean);
        else methods = [defaults[0], only].filter(Boolean);
      }
      A.methods = methods.length ? methods.slice(0, 3) : recorded.slice(0, 2);
      // The framework, findings and evidence follow the comparison's primary (most informative) recording.
      const primary = A.methods.indexOf(comparison.primary);
      A.focus = primary >= 0 ? primary : A.methods.length - 1;
    }
    render();
    if (demo) loadTimelines();
  }

  // ---- live comparison sessions ----------------------------------------------------------
  async function selectSession(id, {live = false, tab = null, follow = null} = {}) {
    if (!A.manifest) return;
    stopPlayback(); stopLive();
    // Opened without a specific session (the "Live vs original" button): follow the newest session, so a
    // comparison started in a terminal appears here by itself, before its first model request.
    if (id === "latest") id = null;
    A.sessionGen = (A.sessionGen || 0) + 1;
    A.followNewest = follow ?? !id;
    A.item = SESSION_ITEM; A.token += 1; const token = A.token;
    A.data = null; A.demo = null; A.selectedTool = null; A.selectedNode = null; A.clock = null; A.t = 0; A.p = 0; A.mode = "replay";
    A.liveDone = new Map(); A.liveChoice = null;
    if (tab) A.tab = tab;
    render();
    try {
      A.sessions = (await (await api("/api/demos/sessions", {evaluator: true})).json()).sessions || [];
    } catch (error) { A.sessions = []; console.error(error); }
    if (token !== A.token) return;
    const session = A.sessions.find((s) => s.id === id) || (id ? null : A.sessions[0]);
    watchSessions();
    if (!session) { render(); return; }
    useSession(session);
    A.mode = live || session.status !== "FINISHED" || !Object.keys(A.demo.comparisons.live.recorded).length ? "live" : "replay";
    if (A.mode === "live") startLive(); else { render(); loadTimelines(); }
  }

  function watchSessions() {
    clearTimeout(A.sessionWatch);
    if (!A.followNewest) return;
    // Its own generation counter: loading a comparison bumps A.token, which must not stop the watch.
    const gen = A.sessionGen;
    A.sessionWatch = setTimeout(async () => {
      if (gen !== A.sessionGen || A.item !== SESSION_ITEM) return;
      try {
        const sessions = (await (await api("/api/demos/sessions", {evaluator: true})).json()).sessions || [];
        if (gen !== A.sessionGen || A.item !== SESSION_ITEM) return;
        if (sessions[0] && sessions[0].id !== A.demo?.session?.id) { selectSession(sessions[0].id, {follow: true}); return; }
      } catch (error) { console.error(error); }
      watchSessions();
    }, 2000);
  }

  function sessionDemo(s) {
    const recorded = {};
    for (const m of [s.original || "raw", ...sessionMethods(s)]) {
      const summary = s.recorded?.[m];
      const done = s.runs.filter((r) => r.method === m && TERMINAL.includes(r.status) && r.status !== "CANCELLED");
      if (summary?.runs?.length) recorded[m] = summary;
      else if (done.length) recorded[m] = {trials: done.length, runs: done.map((r) => ({run_id: r.run_id}))};
    }
    const ex = s.example || {};
    const finished = s.status === "FINISHED";
    return {id: `session:${s.id}`, session: s, key: "live-compare", title: SESSION_ITEM.title,
      benchmark: s.example_label, identity: ex.dataset ? {dataset: ex.dataset, dataset_index: ex.dataset_index} : {},
      livePrefix: `live_${s.id}_`, liveMethods: Object.fromEntries(s.runs.map((r) => [r.run_id, r.method])),
      services: {live: ["Qwen (8222)", "SAM3 (8086)", "OCR (8085)", "Depth/camera (8087)", "tool router (18103)"]},
      comparisons: {live: {label: `${s.method_label} vs the original`, evidence: s.evidence || "LIVE",
        comparison_type: s.same_work ? "fixed_workload" : "adaptive",
        badge: !finished ? "Running now: the runs execute one after the other"
          : s.same_work ? "Both runs made the same tool calls and model turns: the difference is execution"
          : "Natural runs: the model chose its own actions in each run",
        recorded, default: [s.original || "raw", ...sessionMethods(s)], primary: s.method,
        note: `Session ${s.id}, started ${String(s.created_at || "").replace("T", " ").replace(/\+00:00$/, " UTC")} with: ${s.command}. Runs execute one at a time; the order alternates across trials.`}},
      limitation: "Each methodology ran once per trial on a live system; small differences can be run-to-run noise. Use --trials 3 for means."};
  }

  // The timelines endpoint returns at most 6 runs: the original plus up to 5 methods are shown side by side.
  const sessionMethods = (s) => s.methods?.length ? s.methods : [s.method];
  function useSession(session) {
    A.demo = sessionDemo(session); A.kind = "live";
    A.methods = [session.original || "raw", ...sessionMethods(session)].slice(0, 6); A.focus = 1;
  }

  function sessionPicker() {
    const wrap = el("label", "adv-select"); wrap.append(el("span", "", "Session"));
    const choose = el("select"); choose.id = "adv-session";
    for (const s of A.sessions || []) choose.append(new Option(`${s.example_label} · ${sessionMethods(s).length > 1 ? `${sessionMethods(s).length} methods` : s.method_label} vs original · ${s.workers}w · ${String(s.created_at || "").slice(5, 16).replace("T", " ")}${s.status === "FINISHED" ? "" : " · running"}`, s.id));
    choose.value = A.demo?.session?.id || "";
    choose.onchange = () => selectSession(choose.value);
    wrap.append(choose); return wrap;
  }

  function renderSessionEmpty() {
    const box = el("section", "adv-card adv-live");
    box.append(el("h3", "adv-h", "No live comparison yet"),
      el("p", "", "Start one in a terminal. It runs the example now with your methodology and with the original runtime, and appears here automatically:"));
    const area = el("textarea"); area.readOnly = true; area.rows = 1; area.value = SESSION_COMMAND; area.id = "adv-live-command"; box.append(area);
    box.append(el("p", "adv-note", "Options: --dataset, --example (row), --method, --workers 1–4, --trials 1–5. List choices with --list-datasets and --list-methods."));
    box.append(el("p", "adv-note", "Waiting: a session started now appears here automatically."));
    return box;
  }

  function representative(recorded) {
    // The replayed trial is the one whose answer-ready time is closest to the median.
    const runs = (recorded?.runs || []).filter((r) => typeof r.answer_ready_seconds === "number");
    if (!runs.length) return recorded?.runs?.[0] || null;
    const sorted = [...runs].sort((a, b) => a.answer_ready_seconds - b.answer_ready_seconds);
    return sorted[Math.floor((sorted.length - 1) / 2)];
  }

  async function loadTimelines() {
    const comparison = A.demo.comparisons[A.kind];
    const picks = A.methods.map((m) => ({method: m, run: representative(comparison.recorded[m]), recorded: comparison.recorded[m]})).filter((x) => x.run);
    const token = ++A.token;
    try {
      const data = await (await api(`/api/demos/timelines?runs=${encodeURIComponent(picks.map((p) => p.run.run_id).join(","))}`, {evaluator: true})).json();
      if (token !== A.token) return;
      A.data = {evaluator: data.evaluator, runs: picks.map((p, i) => ({...p, timeline: data.timelines[i]}))};
      A.focus = Math.min(A.focus, A.data.runs.length - 1);
      buildClock();
      A.t = A.clock.end; A.p = A.clock.pend;  // whole recording until Play is pressed
      render();
      if (A.autoplay) { A.autoplay = false; restart(); startPlayback(); }
    } catch (error) {
      if (token === A.token) $("#adv-flow-host")?.replaceChildren(el("p", "muted", `Recorded timelines unavailable: ${error.message}`));
      console.error(error);
    }
  }

  function defaultTool(timeline) {
    const tools = timeline?.tools || [];
    const visual = tools.filter((t) => t.artifacts?.length || t.boxes?.length);
    const pick = visual.find((t) => /^Crop|^Grounding/.test(t.label)) || visual.at(-1) || tools.find((t) => t.sources?.length) || tools[0];
    return pick ? pick.index : null;
  }

  // ---- rendering ---------------------------------------------------------------------------
  function render() {
    const host = $("#advisor-view"); if (!host) return;
    // Detach images before revoking their object URLs (a revoked src would log a load error).
    for (const img of host.querySelectorAll("img")) img.removeAttribute("src");
    A.framework = null;
    host.replaceChildren(renderBar());
    if (!A.item) return;
    if (A.item.section === "montecarlo") { host.append(renderMonteCarlo()); revokeUnused(host); return; }
    if (A.item.session && !A.demo) { host.append(A.sessions ? renderSessionEmpty() : el("p", "muted", "Loading live sessions…")); return; }
    host.append(renderIntro(), renderControls(), renderTabs(), renderBottom(), renderAllResults());
    revokeUnused(host);
    if (A.mode === "live") { renderLiveBody(); return; }
    if (A.data) { buildFramework(); updateAll(true); }
  }

  function renderBar() {
    const bar = el("div", "adv-bar");
    const nav = el("nav", "adv-nav"); nav.setAttribute("aria-label", "Presentation examples");
    for (const item of [...ITEMS, ...EXTRA]) {
      const b = el("button", `adv-pill${item.extra ? " extra" : ""}`, item.nav); b.type = "button"; b.dataset.item = item.key;
      b.setAttribute("aria-pressed", String(A.item?.key === item.key)); b.onclick = () => select(item.key); nav.append(b);
    }
    const liveb = el("button", "adv-pill live", SESSION_ITEM.nav); liveb.type = "button"; liveb.dataset.item = SESSION_ITEM.key;
    liveb.setAttribute("aria-pressed", String(A.item?.key === SESSION_ITEM.key)); liveb.onclick = () => selectSession(null); nav.append(liveb);
    const all = el("button", "adv-pill extra", "All results"); all.type = "button";
    all.onclick = () => { setView("technical"); window.StudioDemos?.showSection("summary"); $("#demo-panel")?.scrollIntoView({block: "start"}); };
    nav.append(all);
    bar.append(nav);
    return bar;
  }

  function modeToggle() {
    const modes = el("div", "segmented adv-mode"); modes.setAttribute("role", "radiogroup"); modes.setAttribute("aria-label", "Replay or live");
    for (const [mode, text] of [["replay", A.demo?.session ? "Compare / replay" : "Recorded replay"], ["live", "Live"]]) {
      const b = el("button", "", text); b.type = "button"; b.setAttribute("role", "radio"); b.dataset.mode = mode;
      b.setAttribute("aria-checked", String(A.mode === mode));
      b.onclick = () => {
        if (A.mode === mode) return;
        if (A.demo?.session) { selectSession(A.demo.session.id, {live: mode === "live", follow: A.followNewest}); return; }
        stopPlayback(); A.mode = mode; if (mode === "live") startLive(); else { stopLive(); A.live = null; render(); }
      };
      modes.append(b);
    }
    return modes;
  }

  function comparisonOf() { return A.demo?.comparisons[A.kind]; }

  function renderIntro() {
    const comparison = comparisonOf(); const demo = A.demo;
    const intro = el("section", "adv-intro");
    const left = el("div", "adv-question");
    const timeline = (A.mode === "live" && A.live?.timeline) || A.data?.runs?.[0]?.timeline;
    const identity = comparison?.identity || demo.identity || {};
    const source = identity.dataset ? `${identity.dataset} · sample ${identity.dataset_index}` : (demo.benchmark || "").replace(/\s*\(.*\)$/, "");
    left.append(el("p", "adv-eyebrow", `${A.item.title} · ${source}`));
    const question = (timeline?.question || demo.question || "").split("\n").map((s) => s.trim()).filter(Boolean);
    const q = el("p", "adv-q", question[0] || "—"); q.title = question.join("\n");
    left.append(q);
    if (question.length > 1) {
      const more = el("details", "adv-more"); more.append(el("summary", "", "Full task text"), el("pre", "", question.join("\n"))); left.append(more);
    }
    const gallery = el("div", "adv-inputs"); gallery.id = "adv-inputs";
    const inputs = timeline?.inputs || [];
    const runId = (A.mode === "live" && A.live?.run_id) || A.data?.runs?.[0]?.timeline?.run_id;
    inputs.forEach((artifact, i) => {
      const fig = el("figure", "adv-thumb"); const img = el("img"); img.alt = `Input image ${i + 1}`;
      fig.append(img, el("figcaption", "", inputs.length > 1 ? `Image ${i + 1}` : "Input"));
      fig.onclick = () => showInput(runId, artifact, i, inputs.length);
      attachImage(img, runId, artifact); gallery.append(fig);
    });
    const right = el("div", "adv-objective");
    right.append(el("p", "adv-obj-text", A.item.objective));
    const badges = el("div", "adv-badges");
    badges.append(el("span", "adv-badge evidence", EVIDENCE[comparison.evidence] || comparison.evidence));
    badges.append(el("span", `adv-badge ${comparison.comparison_type}`, comparison.badge ? comparison.badge : comparison.comparison_type === "fixed_workload"
      ? "Fixed workload: identical operations, only execution differs" : "Adaptive: the model may take different paths"));
    right.append(badges);
    intro.append(el("div", "adv-intro-left"), right);
    intro.firstChild.append(gallery, left);
    return intro;
  }

  /** Methodology selectors, replay/live, the shared replay controls and the framework-replay switch. */
  function renderControls() {
    const box = el("section", "adv-controls");
    const comparison = comparisonOf();
    const row = el("div", "adv-selectors");
    const kinds = Object.keys(A.demo.comparisons);
    if (kinds.length > 1) {
      const wrap = el("div", "adv-select"); wrap.append(el("span", "", "Scenario"));
      const tabs = el("div", "segmented adv-kinds"); tabs.setAttribute("role", "radiogroup"); tabs.setAttribute("aria-label", "Scenario");
      for (const kind of kinds) {
        const b = el("button", "", KIND_LABELS[kind] || A.demo.comparisons[kind].label); b.type = "button"; b.setAttribute("role", "radio");
        b.dataset.kind = kind; b.setAttribute("aria-checked", String(kind === A.kind)); b.onclick = () => select(A.item.key, {kind});
        tabs.append(b);
      }
      wrap.append(tabs); row.append(wrap);
    }
    if (A.demo.session) row.append(sessionPicker());
    const keys = A.demo.session ? [...A.methods] : [...new Set([...Object.keys(A.manifest.methods), ...Object.keys(comparison.recorded)])];
    const slot = (index, text) => {
      const wrap = el("label", "adv-select"); wrap.append(el("span", "", text));
      const choose = el("select"); choose.dataset.slot = String(index);
      if (index === 2) choose.append(new Option("— none —", ""));
      for (const key of keys) {
        const recorded = Boolean(comparison.recorded[key]);
        const option = new Option(`${label(key)}${recorded ? "" : " — not recorded"}`, key);
        option.disabled = !recorded; choose.append(option);
      }
      choose.value = A.methods[index] || "";
      choose.onchange = () => {
        stopPlayback();
        const next = [...A.methods]; if (choose.value) next[index] = choose.value; else next.splice(index, 1);
        A.methods = next.filter(Boolean); A.focus = Math.min(A.focus, A.methods.length - 1); A.data = null; A.selectedTool = null; render(); loadTimelines();
      };
      wrap.append(choose); return wrap;
    };
    if (!A.demo.session) row.append(slot(0, "Baseline"), slot(1, "Comparison"));
    if (A.demo.session) { /* a session always compares its methodology with the original */ }
    else if (A.methods.length > 2) row.append(slot(2, "Third"));
    else {
      const add = el("button", "quiet adv-add", "+ third methodology"); add.type = "button";
      add.onclick = () => {
        const candidate = Object.keys(comparison.recorded).find((m) => !A.methods.includes(m));
        if (!candidate) return;
        stopPlayback(); A.methods = [...A.methods, candidate]; A.data = null; render(); loadTimelines();
      };
      row.append(add);
    }
    const mode = modeToggle(); mode.classList.add("adv-mode-right"); row.append(mode);
    box.append(row);
    if (A.mode === "live") return box;
    // Shared replay controls: one clock drives the framework, the timelines, the evidence and the findings.
    const bar = el("div", "adv-replay"); bar.id = "adv-replay";
    const button = (text, title, onClick, id) => { const b = el("button", "adv-rbtn", text); b.type = "button"; b.title = title; b.setAttribute("aria-label", title); if (id) b.id = id; b.onclick = onClick; return b; };
    bar.append(button("⏮", "Restart from the beginning", () => { stopPlayback(); restart(); }, "adv-restart"),
      button("◀", "Previous event", () => step(-1), "adv-prev"),
      button(A.playing ? "❚❚ Pause" : "▶ Play", "Play or pause", () => (A.playing ? stopPlayback() : startPlayback()), "adv-play"),
      button("▶|", "Next event", () => step(1), "adv-next"));
    const slider = el("input"); slider.type = "range"; slider.min = "0"; slider.step = "any"; slider.id = "adv-cursor"; slider.setAttribute("aria-label", "Replay position");
    slider.oninput = () => { stopPlayback(); seekP(Number(slider.value)); };
    const speed = el("select"); speed.id = "adv-speed"; speed.setAttribute("aria-label", "Playback speed");
    for (const v of [0.25, 0.5, 1, 2, 4]) speed.append(new Option(`${v}×`, String(v)));
    speed.value = String(A.speed); speed.onchange = () => { A.speed = Number(speed.value); };
    const pacing = el("select"); pacing.id = "adv-pacing"; pacing.setAttribute("aria-label", "Playback pacing");
    pacing.append(new Option("Presentation pacing", "presentation"), new Option("Recorded time", "recorded"));
    pacing.value = A.pacing; pacing.onchange = () => { const t = A.t; A.pacing = pacing.value; buildClock(); seekT(t); };
    const clock = el("span", "adv-clock"); clock.id = "adv-clock";
    bar.append(slider, clock, speed, pacing);
    box.append(bar);
    if (A.data && A.data.runs.length > 1) {
      const pick = el("div", "adv-driver"); pick.id = "adv-driver-wrap";
      pick.append(el("span", "", "Framework replay:"));
      const seg = el("div", "segmented"); seg.id = "adv-driver"; seg.setAttribute("role", "radiogroup"); seg.setAttribute("aria-label", "Recording shown in the framework");
      A.data.runs.forEach((r, i) => {
        const b = el("button", "", label(r.method)); b.type = "button"; b.setAttribute("role", "radio"); b.dataset.index = String(i);
        b.setAttribute("aria-checked", String(i === A.focus)); b.onclick = () => setFocus(i);
        seg.append(b);
      });
      pick.append(seg); row.insertBefore(pick, mode);
    }
    return box;
  }

  function renderTabs() {
    const wrap = el("section", "adv-tabs-wrap");
    const tabs = el("div", "adv-tabs"); tabs.setAttribute("role", "tablist");
    for (const [key, text] of [["flow", "Execution flow"], ["performance", "Performance comparison"]]) {
      const b = el("button", "adv-tab", text); b.type = "button"; b.setAttribute("role", "tab"); b.dataset.tab = key;
      b.setAttribute("aria-selected", String(A.tab === key)); b.onclick = () => setTab(key);
      tabs.append(b);
    }
    wrap.append(tabs);
    const flow = el("div", "adv-pane adv-flow-pane"); flow.id = "adv-pane-flow"; flow.dataset.pane = "flow";
    const stage = el("div", "adv-stage");
    const host = el("div", "adv-flow-host"); host.id = "adv-flow-host";
    const drawer = el("aside", "adv-drawer"); drawer.id = "adv-drawer";
    stage.append(host, drawer);
    const now = el("p", "adv-now"); now.id = "adv-now"; now.setAttribute("aria-live", "polite");
    const strip = el("div", "adv-flow-timeline"); strip.id = "adv-flow-timeline";
    flow.append(now, stage, strip);
    const perf = el("div", "adv-pane adv-perf-pane"); perf.id = "adv-pane-performance"; perf.dataset.pane = "performance";
    if (A.mode !== "live") {
      if (!A.data) { host.append(el("p", "muted", "Loading recorded timelines…")); }
      else {
        const evidence = el("div", "adv-card adv-perf-evidence"); evidence.id = "adv-perf-evidence";
        perf.append(renderHeadline(), renderTimelines(), renderExplanation(), evidence);
      }
    }
    wrap.append(flow, perf);
    flow.classList.toggle("hidden", A.tab !== "flow"); perf.classList.toggle("hidden", A.tab !== "performance");
    return wrap;
  }

  function setTab(key) {
    A.tab = key;
    for (const b of document.querySelectorAll(".adv-tab")) b.setAttribute("aria-selected", String(b.dataset.tab === key));
    $("#adv-pane-flow")?.classList.toggle("hidden", key !== "flow");
    $("#adv-pane-performance")?.classList.toggle("hidden", key !== "performance");
    updateAll(true);
  }

  function setFocus(index) {
    if (!A.data || index === A.focus || !A.data.runs[index]) return;
    const t = A.t; A.focus = index; A.selectedTool = null; A.selectedNode = null;
    for (const b of document.querySelectorAll("#adv-driver button")) b.setAttribute("aria-checked", String(Number(b.dataset.index) === index));
    for (const [i, card] of document.querySelectorAll(".adv-stat").entries()) card.classList.toggle("focus", i === index);
    for (const [i, block] of document.querySelectorAll("#adv-timelines .adv-tl").entries()) block.classList.toggle("focus", i === index);
    buildFramework(); buildClock(); seekT(t);
  }

  function verdict(evaluation) {
    if (!evaluation) return null;
    if (evaluation.evaluation && typeof evaluation.evaluation.correct === "boolean") return evaluation.evaluation.correct;
    const row = evaluation.official_evaluation?.row || {};
    const v = ["hit", "exact_match", "correct", "score"].map((k) => row[k]).find((x) => typeof x === "boolean" || x === 0 || x === 1);
    return v === undefined ? null : Boolean(Number(v));
  }

  function renderHeadline() {
    const comparison = comparisonOf(); const runs = A.data.runs;
    const fixed = comparison.comparison_type === "fixed_workload";
    const head = el("div", "adv-headline");
    const baseRec = runs[0].recorded;
    runs.forEach((r, i) => {
      const card = el("div", `adv-stat${i === A.focus ? " focus" : ""}`);
      const trials = r.recorded.trials || r.recorded.runs?.length || 1;
      card.append(el("span", "adv-stat-method", label(r.method)));
      card.append(el("strong", "adv-stat-value", ms(r.recorded.answer_ready_mean)));
      card.append(el("span", "adv-stat-note", trials > 1 ? `mean of ${trials} trials (± ${ms(r.recorded.answer_ready_sd)})` : A.demo.session ? "single live run" : "single recorded run"));
      if (i > 0 && fixed && baseRec.answer_ready_mean && r.recorded.answer_ready_mean) {
        const ratio = baseRec.answer_ready_mean / r.recorded.answer_ready_mean;
        card.append(el("span", `adv-speedup ${ratio >= 1 ? "faster" : "slower"}`, ratio >= 1
          ? `${ratio.toFixed(2)}× faster than ${label(runs[0].method)}` : `${(1 / ratio).toFixed(2)}× slower than ${label(runs[0].method)}`));
      } else if (i > 0 && !fixed && A.demo.session && baseRec.answer_ready_mean && r.recorded.answer_ready_mean) {
        const ratio = baseRec.answer_ready_mean / r.recorded.answer_ready_mean;
        card.append(el("span", `adv-speedup ${ratio >= 1 ? "faster" : "slower"}`, `${ratio >= 1 ? `${ratio.toFixed(2)}× faster` : `${(1 / ratio).toFixed(2)}× slower`} than the original`));
        card.append(el("span", "adv-stat-note", "the model's actions differed between runs, so part of this is different work"));
      } else if (i > 0 && !fixed) {
        const diff = (r.recorded.answer_ready_mean || 0) - (baseRec.answer_ready_mean || 0);
        card.append(el("span", "adv-speedup neutral", `${diff >= 0 ? "+" : "−"}${ms(Math.abs(diff))} vs ${label(runs[0].method)} · different work, not a scheduler speed-up`));
      }
      const drained = r.timeline.resource_drained_seconds; const ready = r.timeline.answer_ready_seconds;
      if (drained && ready && drained - ready > Math.max(0.05, 0.1 * ready)) card.append(el("span", "adv-stat-warn", `work continued ${ms(drained - ready)} after the answer (replayed run)`));
      if (A.data.evaluator && typeof r.recorded.correct === "number") card.append(el("span", `adv-eval ${r.recorded.correct === trials ? "ok" : "bad"}`,
        trials > 1 ? `${r.recorded.correct}/${trials} correct` : r.recorded.correct ? "Correct" : "Incorrect"));
      card.onclick = () => setFocus(i);
      card.title = "Show this run in the framework, findings and evidence";
      head.append(card);
    });
    const note = el("p", "adv-headline-note");
    if (comparison.fastest_measured) note.append(el("strong", "", `Fastest measured: ${label(comparison.fastest_measured)}`), el("br"));
    note.append(document.createTextNode(fixed ? "Same required operations in every run; speed-ups compare trial means."
      : "Natural runs: each methodology's model chose its own actions."));
    head.append(note);
    return head;
  }

  // ---- timelines -------------------------------------------------------------------------
  const shortAgent = (a) => (/^worker_(\d+)$/.test(a || "") ? `W${Number(a.split("_")[1])}` : agentName(a));
  function laneKey(tool, multiWorker) { return `${multiWorker ? `${shortAgent(tool.agent)} · ` : ""}${tool.label}`; }

  function lanePlan(runs) {
    const multiWorker = runs.some((r) => (r.timeline.workers || []).length > 1);
    let keys = [];
    for (const r of runs) for (const t of r.timeline.tools || []) { const k = laneKey(t, multiWorker); if (!keys.includes(k)) keys.push(k); }
    let group = false;
    if (keys.length > 9) {  // many calls: one lane per tool type (and worker)
      group = true; keys = [];
      for (const r of runs) for (const t of r.timeline.tools || []) { const k = groupKey(t, multiWorker); if (!keys.includes(k)) keys.push(k); }
    }
    const agents = [...new Set(runs.flatMap((r) => (r.timeline.model || []).map((m) => m.agent)))]
      .sort((a, b) => (a === "coordinator" ? -1 : b === "coordinator" ? 1 : a.localeCompare(b)));
    const planning = runs.some((r) => (r.timeline.planning || []).length);
    return {multiWorker, group, keys, agents: multiWorker ? agents : ["*"], planning};
  }
  const groupKey = (t, multiWorker) => `${multiWorker ? `${shortAgent(t.agent)} · ` : ""}${t.label.split(" · ")[0]}`;

  function scaleOf(runs) {
    if (A.zoom) return Math.max(...runs.map((r) => r.timeline.tool_span_seconds || 0), 0.001) * 1.04;
    return Math.max(...runs.map((r) => {
      const t = r.timeline;
      return Math.max(t.answer_ready_at || 0, ...(t.tools || []).map((x) => x.end), ...(t.model || []).map((x) => x.end));
    }), 0.001) * 1.02;
  }

  function renderTimelines() {
    const runs = A.data.runs; const plan = lanePlan(runs); const scale = scaleOf(runs);
    const wrap = el("div", "adv-timelines"); wrap.id = "adv-timelines";
    const controls = el("div", "adv-play");
    const zoom = el("label", "adv-zoom"); const box = el("input"); box.type = "checkbox"; box.checked = A.zoom;
    box.onchange = () => { A.zoom = box.checked; const t = A.t; render(); seekT(t); };
    zoom.append(box, document.createTextNode(" Tool activity only"));
    controls.append(el("span", "adv-note", "All runs share one elapsed-time scale; the cursor follows the shared replay."), zoom);
    wrap.append(controls);
    runs.forEach((r, i) => wrap.append(timelineBlock(r, i, plan, scale, i === runs.length - 1)));
    wrap.append(legend(runs));
    if (A.zoom) wrap.append(el("p", "adv-note", "Tool activity only: each timeline starts at its first tool call; model time outside that window is hidden. Same scale for every run."));
    return wrap;
  }

  // ---- replay clock ----------------------------------------------------------------------------
  // Recorded time t (seconds since the driving run's first event) is what every view shows.
  // Playback time p is how the presenter experiences it: in presentation pacing each gap between
  // visible events lasts between MIN_GAP and MAX_GAP playback seconds (short operations become
  // watchable, long idle model calls are compressed). Ordering and concurrency are preserved
  // because the mapping is monotonic; recorded durations shown in the views never change.
  const SIG = 0.9, MIN_GAP = 0.55, MAX_GAP = 2.0;
  function driving() { return A.mode === "live" ? null : (A.data?.runs[A.focus] || A.data?.runs.at(-1)); }

  function buildClock() {
    const run = driving(); if (!run) return;
    const end = scaleOf(A.data.runs);
    const probe = new window.StudioAdvisorFlow.Framework(document.createElement("div"), run, frameworkOptions(run), {dry: true});
    const keys = [0, ...probe.keyTimes().filter((x) => x > 0 && x < end), end];
    const P = [0];
    for (let i = 1; i < keys.length; i += 1) {
      const gap = keys[i] - keys[i - 1];
      P.push(P[i - 1] + (A.pacing === "recorded" ? gap : Math.min(MAX_GAP, Math.max(MIN_GAP, gap))));
    }
    const events = [...new Set(probe.signals.map((s) => Math.round(s.at * 1e4) / 1e4))].sort((a, b) => a - b);
    A.clock = {keys, P, end, pend: P.at(-1), events};
  }

  function toP(t) {
    const c = A.clock; if (!c) return 0;
    if (t <= 0) return 0; if (t >= c.end) return c.pend;
    let i = 1; while (i < c.keys.length && c.keys[i] < t) i += 1;
    const k0 = c.keys[i - 1], k1 = c.keys[i]; const f = k1 > k0 ? (t - k0) / (k1 - k0) : 0;
    return c.P[i - 1] + f * (c.P[i] - c.P[i - 1]);
  }
  function toT(p) {
    const c = A.clock; if (!c) return 0;
    if (p <= 0) return 0; if (p >= c.pend) return c.end;
    let i = 1; while (i < c.P.length && c.P[i] < p) i += 1;
    const p0 = c.P[i - 1], p1 = c.P[i]; const f = p1 > p0 ? (p - p0) / (p1 - p0) : 0;
    return c.keys[i - 1] + f * (c.keys[i] - c.keys[i - 1]);
  }
  const isComplete = () => !A.clock || A.t >= A.clock.end - 1e-9;
  function seekP(p) { if (!A.clock) return; A.p = Math.max(0, Math.min(A.clock.pend, p)); A.t = toT(A.p); updateAll(); }
  function seekT(t) { if (!A.clock) return; A.t = Math.max(0, Math.min(A.clock.end, t)); A.p = toP(A.t); updateAll(); }
  function restart() { seekP(0); }
  /** Jump to the previous/next recorded event and pause with its signal in flight. */
  function step(direction) {
    stopPlayback(); if (!A.clock) return;
    const marks = A.clock.events.map((e) => toP(e) + SIG * 0.45);
    const target = direction > 0 ? marks.find((p) => p > A.p + 1e-3) : [...marks].reverse().find((p) => p < A.p - 1e-3);
    seekP(target === undefined ? (direction > 0 ? A.clock.pend : 0) : target);
  }

  function startPlayback() {
    stopPlayback(); if (!A.clock) return;
    if (isComplete()) seekP(0);
    A.playing = true; const button = $("#adv-play"); if (button) button.textContent = "❚❚ Pause";
    let last = performance.now(); const token = A.token; const clock = A.clock;
    const tick = (now) => {
      if (!A.playing || token !== A.token || clock !== A.clock) return;  // a new selection cancels this callback chain
      A.p = Math.min(A.clock.pend, A.p + ((now - last) / 1000) * A.speed); last = now;
      A.t = toT(A.p); updateAll();
      if (A.p >= A.clock.pend) { stopPlayback(); updateAll(true); return; }
      A.raf = requestAnimationFrame(tick);
    };
    A.raf = requestAnimationFrame(tick);
  }
  function stopPlayback() {
    A.playing = false; if (A.raf) cancelAnimationFrame(A.raf); A.raf = null;
    const b = $("#adv-play"); if (b) b.textContent = "▶ Play";
  }
  const complete = () => A.mode === "live" ? TERMINAL.includes(A.live?.timeline?.status) : isComplete();
  const TERMINAL = ["COMPLETED", "FAILED", "TIMED_OUT", "BUDGET_EXHAUSTED", "CANCELLED"];

  // ---- one update for every synchronized view -------------------------------------------------
  function updateAll(force = false) {
    if (A.mode === "live" || !A.data || !A.clock) return;
    refreshCursor();
    const slider = $("#adv-cursor"); if (slider) { slider.max = String(A.clock.pend); slider.value = String(A.p); }
    const clock = $("#adv-clock");
    if (clock) {
      const paced = A.pacing === "presentation";
      clock.textContent = isComplete() ? "complete recording" : `recorded t = ${secs(A.t, A.t < 10 ? 3 : 1)}${paced ? " · presentation pacing (playback time ≠ recorded time)" : ""}`;
    }
    if (A.framework && A.tab === "flow") {
      const run = driving();
      A.framework.update(A.t, (s) => A.p - toP(s.at), {complete: isComplete(), sig: SIG, selectedTool: A.selectedTool});
      updateNow(run);
    }
    // Text panels change only when the replay crosses an event boundary.
    const index = A.clock.keys.findIndex((k) => k > A.t + 1e-9);
    if (force || index !== A.lastIndex) { A.lastIndex = index; updateFindings(); updateAnswers(); updateDrawer(); }
  }

  function refreshCursor() {
    const t = A.mode === "live" ? Infinity : A.t;
    for (const svg of document.querySelectorAll("#advisor-view .adv-svg")) {
      const scale = Number(svg.dataset.scale); const origin = Number(svg.dataset.origin);
      const cursor = svg.querySelector(".adv-cursor"); const x0 = Number(cursor.dataset.x0); const w = Number(cursor.dataset.w);
      const done = t >= scale - 1e-9 || isComplete();
      const cx = x0 + Math.max(0, Math.min(1, (t - origin) / scale)) * w;
      cursor.setAttribute("x1", cx); cursor.setAttribute("x2", cx); cursor.classList.toggle("hidden", done);
      for (const node of svg.querySelectorAll("[data-start]")) {
        const start = Number(node.dataset.start);
        node.classList.toggle("future", !done && start > t);
        if (node.tagName === "rect" && node.dataset.end !== undefined) {
          const end = Number(node.dataset.end);
          const full = node.dataset.fullWidth || node.getAttribute("width"); node.dataset.fullWidth = full;
          if (!done && t < end && t >= start) {
            node.setAttribute("width", Math.max(1.5, Math.min(Number(full), cx - Number(node.getAttribute("x"))))); node.classList.add("running");
          } else { node.setAttribute("width", full); node.classList.remove("running"); }
        }
      }
    }
  }

  // ---- framework -------------------------------------------------------------------------------
  function frameworkOptions(run) {
    const comparison = comparisonOf();
    const evidence = A.mode === "live" ? (A.demo.session?.scripted || A.demo.id === 4 || (A.demo.id === 1 && A.kind === "fixed") ? "scripted" : "REAL") : comparison.evidence;
    const scripted = /FIXTURE|CONTROLLED|scripted/.test(evidence || "");
    const m = base(run.method);
    return {raw: m === "raw", scripted,
      modelLabel: "Model interface",
      schedulerLabel: SCHEDULER_SHORT[m] || m,
      onSelect: (kind, id) => { A.selectedNode = id; if (A.mode === "live") fillLiveDrawer(); else updateDrawer(); }};
  }

  function buildFramework() {
    const host = $("#adv-flow-host"); const run = driving(); if (!host || !run) return;
    A.framework = new window.StudioAdvisorFlow.Framework(host, run, frameworkOptions(run));
    const strip = $("#adv-flow-timeline");
    if (strip) {
      const plan = lanePlan([run]); const scale = scaleOf(A.data.runs);
      strip.replaceChildren(timelineBlock(run, A.focus, plan, scale, true, 1600), legend([run]));
    }
    const legendBox = el("div", "fw-key");
    const add = (cls, text) => { const s = el("span"); s.append(el("i", `fw-dot ${cls}`), document.createTextNode(text)); legendBox.append(s); };
    add("model", "model request / response"); add("request", "tool request / dispatch"); add("evidence", "observation returned");
    add("control", "assignment"); add("report", "report to coordinator");
    if ((run.timeline.flow || []).some((f) => f.type === "message" && f.message === "hypothesis")) add("peer", "peer message");
    if ((run.timeline.planning || []).length) add("planning", "Monte Carlo planning");
    if ((run.timeline.tools || []).some((x) => x.speculative)) add("speculative", "speculative work");
    if ((run.timeline.markers || []).some((m) => m.kind === "PLAN_DEPENDENCY_READY")) add("private", "private dependency-ready (scheduler only)");
    host.append(legendBox);
  }

  /** One line describing the newest recorded event at the replay position (no invented reasoning). */
  function updateNow(run) {
    const box = $("#adv-now"); if (!box || !run) return;
    const t = run.timeline; const visible = (t.flow || []).filter((f) => f.at <= A.t + 1e-9);
    const physical = [];
    for (const x of t.tools || []) {
      if (x.start <= A.t && A.t < x.end) physical.push(`${agentName(x.agent)} · ${x.label} running`);
      else if (x.queue_wait > 0.002 && x.start - x.queue_wait <= A.t && A.t < x.start) physical.push(`${agentName(x.agent)} · ${x.label} waiting for capacity`);
    }
    const last = visible.at(-1);
    const describe = (f) => {
      if (!f) return "Press Play to watch the investigation from the coordinator's first step.";
      const who = agentName(f.agent);
      switch (f.type) {
        case "task": return "Task received: image and question delivered to the coordinator.";
        case "model_start": return `${who} · MODEL PROCESSING — inference request in progress (private reasoning is not shown; only recorded actions are).`;
        case "model_end": return `${who} · model response received.`;
        case "decision": return `${who} · ACTION SELECTED — ${f.text}${f.rationale ? ` Rationale: ${f.rationale}` : " (no public rationale recorded)"}`;
        case "plan_request": return `${who} · ACTION SELECTED — ${f.label} submitted to the PARSEC-VL execution layer.`;
        case "plan_declared": return `${who} · plan declared by the ${f.proposer || "model"}${f.rationale ? `: “${f.rationale}”` : ""}.`;
        case "plan_selected": return `${who} · strategy selected: ${f.path || "plan"}${f.speculative ? ` with ${f.speculative} speculative alternative(s)` : ""}.`;
        case "tool_request": return `${who} · ACTION SELECTED — ${f.label}${f.plan_action ? " (plan action, published at commit)" : ""}.`;
        case "tool_started": return `${who} · ACTION SELECTED — ${window.StudioAdvisorFlow.toolName(f.tool)} is now executing.`;
        case "observation": return `${who} · OBSERVATION RECEIVED — ${f.label || window.StudioAdvisorFlow.toolName(f.tool)}: ${f.summary || "returned"}.`;
        case "plan_result": return `${who} · plan result received (${f.summary}).`;
        case "memory": return `${who} · ${f.memory === "notebook" ? "wrote its optional notebook" : "evidence entered working memory"}.`;
        case "message": return `${who} → ${agentName(f.to)} · ${f.message.replaceAll("_", " ")}.`;
        case "agent_status": return `${who} · ${f.status}${f.text ? `: ${f.text}` : ""}.`;
        case "coordinator": return `Coordinator · ${f.status}${f.text ? `: ${f.text}` : ""}.`;
        case "final": return `Coordinator · FINAL ANSWER “${f.text}”.`;
        default: return `${who} · ${f.type}`;
      }
    };
    const text = `${describe(last)}${physical.length ? `  ·  Now: ${physical.join("; ")}` : ""}`;
    if (box.textContent !== text) box.textContent = text;
  }

  function timelineBlock(r, index, plan, scale, axis = true, width = 1000) {
    const t = r.timeline;
    const block = el("div", `adv-tl${index === A.focus ? " focus" : ""}`); block.dataset.run = t.run_id; block.dataset.method = r.method;
    const head = el("div", "adv-tl-head");
    const name = el("button", "adv-tl-name", label(r.method)); name.type = "button";
    name.onclick = () => setFocus(index);
    const trials = r.recorded.trials || r.recorded.runs?.length || 1;
    const runIndex = (r.recorded.runs || []).findIndex((x) => x.run_id === t.run_id) + 1;
    const kind = A.mode === "live" ? `live run · ${t.status || "RUNNING"}` : trials > 1 ? `${A.demo?.session ? "live" : "replayed"} trial ${runIndex} of ${trials} (median)` : A.demo?.session ? "live run (this session)" : "recorded run";
    head.append(name, el("span", "adv-tl-meta", `${kind} · ${t.answer_ready_at === null || t.answer_ready_at === undefined ? "no answer yet" : `answer at ${secs(t.answer_ready_at, 3)}`}`
      + ` · ${t.physical_tool_calls} tool call${t.physical_tool_calls === 1 ? "" : "s"}${t.overlapping_tool_pairs ? ` · ${t.overlapping_tool_pairs} overlapping pair${t.overlapping_tool_pairs === 1 ? "" : "s"}` : ""}`
      + `${t.queue_wait_seconds > 0.02 ? ` · ${secs(t.queue_wait_seconds)} queued` : ""}`));
    block.append(head, timelineSvg(r, plan, scale, axis, width));
    return block;
  }

  function timelineSvg(r, plan, scale, axis = true, width = 1000) {
    const t = r.timeline;
    const lanes = [];
    for (const agent of plan.agents) lanes.push({id: `m:${agent}`, text: agent === "*" ? "Model requests" : `${shortAgent(agent) === "Coordinator" ? "Coordinator" : shortAgent(agent)} model`, kind: "model"});
    if (plan.planning) lanes.push({id: "planning", text: "Plan evaluation", kind: "planning"});
    for (const key of plan.keys) lanes.push({id: `t:${key}`, text: key, kind: "tool"});
    const labelW = 200, right = 14, top = 4, rowH = 22, modelH = 15;
    const heights = lanes.map((l) => (l.kind === "model" ? modelH : rowH));
    const ys = []; let y = top; for (const h of heights) { ys.push(y); y += h; }
    const bottom = y; const height = bottom + (axis ? 22 : 4);
    const offset = A.zoom ? Math.min(...(t.tools || []).map((x) => x.start - x.queue_wait), Infinity) : 0;
    const origin = Number.isFinite(offset) ? offset : 0;
    const x = (s) => labelW + Math.max(0, Math.min(1, (s - origin) / scale)) * (width - labelW - right);
    const svg = svgNode("svg", {viewBox: `0 0 ${width} ${height}`, class: "adv-svg", role: "img",
      "aria-label": `${label(r.method)} execution timeline`, "data-scale": scale.toFixed(4), "data-origin": origin.toFixed(4)});
    lanes.forEach((lane, i) => {
      if (i % 2 === 0) svg.append(svgNode("rect", {x: 0, y: ys[i], width, height: heights[i], class: "adv-lane-bg"}));
      svg.append(svgNode("text", {x: 6, y: ys[i] + heights[i] / 2 + 4, class: `adv-lane-label ${lane.kind}`}, lane.text.length > 30 ? `${lane.text.slice(0, 29)}…` : lane.text));
    });
    const laneIndex = (id) => lanes.findIndex((l) => l.id === id);
    const bars = svgNode("g", {class: "adv-bars"}); svg.append(bars);
    const bar = (i, a, b, cls, title, attrs = {}) => {
      const h = heights[i]; const pad = lanes[i].kind === "model" ? 4 : 4;
      const node = svgNode("rect", {x: x(a), y: ys[i] + pad, width: Math.max(2, x(b) - x(a)), height: h - 2 * pad, rx: 3, class: cls,
        "data-start": a, "data-end": b, ...attrs});
      bars.append(titled(node, title)); return node;
    };
    for (const m of t.model || []) bar(laneIndex(plan.agents[0] === "*" ? "m:*" : `m:${m.agent}`), m.start, m.end, `adv-bar model${m.agent === "coordinator" ? " coordinator" : ""}`,
      `${agentName(m.agent)} model request: ${secs(m.start, 3)} → ${secs(m.end, 3)}`);
    for (const p of t.planning || []) bar(laneIndex("planning"), p.start, Math.max(p.end, p.start + scale / 300), "adv-bar planning",
      `Monte Carlo ${p.purpose ? p.purpose.replace("_", " ") : "planning"}: ${p.candidates} candidate(s), ${(p.rollouts || 0).toLocaleString()} rollouts, ${p.backend}, ${ms(p.end - p.start)}`);
    const toolRects = new Map();
    for (const tool of t.tools || []) {
      const key = plan.group ? groupKey(tool, plan.multiWorker) : laneKey(tool, plan.multiWorker);
      const i = laneIndex(`t:${key}`); if (i < 0) continue;
      if (tool.queue_wait > 0.002) bar(i, tool.start - tool.queue_wait, tool.start, "adv-bar queue", `${tool.label}: waited ${secs(tool.queue_wait, 3)} in the scheduler queue${tool.pool ? ` (${tool.pool.replace(/^service:/, "")})` : ""}`);
      const cancelled = (t.markers || []).some((m) => m.kind === "SPECULATIVE_TASK_CANCEL_REQUESTED" && m.action && m.action === tool.action);
      const cls = `adv-bar ${tool.speculative ? "speculative" : "tool"}${tool.ok === false ? " failed" : ""}${cancelled ? " wasted" : ""}${A.selectedTool === tool.index && r === A.data?.runs[A.focus] ? " selected" : ""}`;
      const rect = bar(i, tool.start, tool.end, cls, `${agentName(tool.agent)} · ${tool.label}: ${secs(tool.start, 3)} → ${secs(tool.end, 3)}${tool.speculative ? " · speculative" : ""}${cancelled ? " · not needed (cancel requested while running; result discarded)" : ""}\n${tool.summary || ""}`,
        {"data-tool": tool.index});
      rect.style.cursor = "pointer";
      rect.addEventListener("click", () => selectTool(r, tool));
      if (tool.action) toolRects.set(tool.action, {i, start: tool.start, end: tool.end});
    }
    // Declared dependencies: arrow from the producing action's end to the consuming action's start.
    for (const dep of t.dependencies || []) {
      const a = toolRects.get(dep.from); const b = toolRects.get(dep.to);
      if (!a || !b) continue;
      const x1 = x(a.end), y1 = ys[a.i] + heights[a.i] / 2, x2 = x(b.start), y2 = ys[b.i] + heights[b.i] / 2;
      const mid = (x1 + x2) / 2;
      bars.append(titled(svgNode("path", {d: `M${x1},${y1} C${mid + 12},${y1} ${mid - 12},${y2} ${x2 - 2},${y2}`, class: "adv-dep",
        "data-start": b.start, "marker-end": "url(#adv-arrow)"}), `${dep.to} depends on ${dep.from}`));
    }
    const defs = svgNode("defs"); const marker = svgNode("marker", {id: "adv-arrow", viewBox: "0 0 8 8", refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: "auto"});
    marker.append(svgNode("path", {d: "M0,0 L8,4 L0,8 z", class: "adv-dep-head"})); defs.append(marker); svg.prepend(defs);
    const symbols = {PLAN_DEPENDENCY_READY: ["▲", "input ready: dependent action may start"], SPECULATIVE_RESULT_ADOPTED: ["★", "speculative result adopted"],
      SPECULATIVE_TASK_CANCEL_REQUESTED: ["✕", "cancel requested for unneeded speculative work"]};
    for (const m of t.markers || []) {
      const symbol = symbols[m.kind]; if (!symbol) continue;
      const target = toolRects.get((m.action || "").split(",")[0].trim());
      const yy = target ? ys[target.i] - 1 + heights[target.i] : bottom + 14;
      bars.append(titled(svgNode("text", {x: x(m.at), y: yy, class: `adv-marker ${m.kind.toLowerCase()}`, "text-anchor": "middle", "data-start": m.at}, symbol[0]),
        `${symbol[1]}${m.action ? ` (${m.action})` : ""} at ${secs(m.at, 3)}${m.backend_cancelled === false ? " · the backend call was already running and finished" : ""}`));
    }
    if (t.answer_ready_at !== null && t.answer_ready_at !== undefined) {
      const ax = x(t.answer_ready_at);
      bars.append(titled(svgNode("line", {x1: ax, x2: ax, y1: top, y2: bottom, class: "adv-answer", "data-start": t.answer_ready_at}), `answer ready at ${secs(t.answer_ready_at, 3)}`));
      const left = ax > width - right - 60;
      bars.append(svgNode("text", {x: left ? ax - 4 : ax + 4, y: top + 11, class: "adv-answer-label", "text-anchor": left ? "end" : "start", "data-start": t.answer_ready_at}, "answer"));
    }
    // Axis with elapsed-time ticks from a shared origin.
    const step = niceStep(scale / 6);
    for (let s = 0; s <= scale + 1e-9; s += step) {
      const xx = labelW + (s / scale) * (width - labelW - right);
      svg.insertBefore(svgNode("line", {x1: xx, x2: xx, y1: top, y2: bottom, class: "adv-grid"}), bars);
      if (axis) svg.append(svgNode("text", {x: xx, y: bottom + 16, class: "adv-tick", "text-anchor": "middle"}, tickLabel(s, step)));
    }
    if (axis) svg.append(svgNode("line", {x1: labelW, x2: width - right, y1: bottom + 1, y2: bottom + 1, class: "adv-axis"}));
    svg.append(svgNode("line", {x1: 0, x2: 0, y1: top, y2: bottom, class: "adv-cursor", "data-x0": labelW, "data-w": width - labelW - right}));
    return svg;
  }

  function niceStep(raw) { const p = 10 ** Math.floor(Math.log10(raw)); return [1, 2, 5, 10].map((m) => m * p).find((s) => s >= raw) || raw; }
  function tickLabel(s, step) { return step < 1 ? `${Math.round(s * 1000)} ms` : `${s % 1 === 0 ? s.toFixed(0) : s.toFixed(1)} s`; }

  function legend(runs) {
    const host = el("div", "adv-legend");
    const tl = runs.map((r) => r.timeline);
    const items = [["model", "Model request", true], ["tool", "Tool execution", tl.some((t) => t.tools?.some((x) => !x.speculative))],
      ["speculative", "Speculative tool", tl.some((t) => t.tools?.some((x) => x.speculative))],
      ["queue", "Waiting for a shared resource", tl.some((t) => t.tools?.some((x) => x.queue_wait > 0.002))],
      ["planning", "Monte Carlo planning", tl.some((t) => t.planning?.length)]];
    for (const [cls, text, present] of items) if (present) { const s = el("span"); s.append(el("i", `sw ${cls}`), document.createTextNode(text)); host.append(s); }
    const marks = [["▲ input ready (dependent action may start)", tl.some((t) => t.dependency_ready)],
      ["→ declared dependency", tl.some((t) => t.dependencies?.length)], ["★ speculative result adopted", tl.some((t) => t.speculative?.SPECULATIVE_RESULT_ADOPTED)],
      ["✕ unneeded speculative work (hatched)", tl.some((t) => t.speculative?.SPECULATIVE_TASK_CANCEL_REQUESTED)], ["┊ answer ready", true]];
    for (const [text, present] of marks) if (present) host.append(el("span", "mark", text));
    return host;
  }

  function decisionFlow(t) {
    const box = el("div", "adv-decision");
    box.append(el("h4", "adv-h4", "Planning decision"));
    const plans = t.planning || [];
    const rows = el("dl", "adv-dl");
    const cand = Math.max(0, ...plans.map((p) => p.candidates || 0));
    const add = (k, v) => rows.append(el("dt", "", k), el("dd", "", v));
    if (plans.length) {
      add("Candidates", String(cand));
      add("Rollouts", plans.map((p) => `${(p.rollouts || 0).toLocaleString()} (${(p.purpose || "plan").replace("_", " ")}${p.stop_reason ? `, ${p.stop_reason.replaceAll("_", " ")}` : ""})`).join(" · "));
      add("Backend", plans[0].backend);
      add("Planning time", ms(plans.reduce((s, p) => s + (p.end - p.start), 0)));
    } else add("Monte Carlo", "not used");
    box.append(rows);
    const branches = el("ul", "adv-branches");
    for (const b of t.branches || []) {
      const spec = (t.tools || []).filter((x) => x.branch === b.name && x.speculative);
      const name = b.name === "primary" ? "Primary branch" : "Alternative branch";
      let outcome;
      if (b.outcome === "winning") outcome = b.name === "primary" ? "succeeded" : spec.length ? "adopted ★ (started speculatively)" : "used after the primary failed";
      else if (b.name === "primary") outcome = "did not satisfy its goal";
      else outcome = spec.length ? `not needed ✕ · ${spec.length} wasted call${spec.length > 1 ? "s" : ""} (already running; charged, result discarded)` : "not started";
      const li = el("li", b.outcome === "winning" ? "win" : spec.length ? "waste" : ""); li.append(el("strong", "", name), document.createTextNode(` — ${outcome}`));
      branches.append(li);
    }
    box.append(branches);
    return box;
  }

  // ---- explanation ---------------------------------------------------------------------------
  function explanation() {
    const comparison = comparisonOf(); const runs = A.data.runs;
    const fixed = comparison.comparison_type === "fixed_workload";
    const b = runs[0]; const lines = [];
    const bt = b.timeline;
    for (const r of runs.slice(1)) {
      const t = r.timeline; const name = label(r.method); const bname = label(b.method);
      if (fixed) {
        const faster = (r.recorded.answer_ready_mean || 0) < (b.recorded.answer_ready_mean || 0);
        if (!faster) lines.push(`${bname} is faster than ${name} in this workload (${ms(b.recorded.answer_ready_mean)} vs ${ms(r.recorded.answer_ready_mean)}, trial means).`);
        if (t.overlapping_tool_pairs > bt.overlapping_tool_pairs) lines.push(`${name} ran ${t.overlapping_tool_pairs} pair${t.overlapping_tool_pairs > 1 ? "s" : ""} of tool operations at the same time (${bname}: ${bt.overlapping_tool_pairs}), so the tool span fell from ${ms(bt.tool_span_seconds)} to ${ms(t.tool_span_seconds)} in the replayed trials.`);
        if (t.dependency_ready > bt.dependency_ready) lines.push(`${name} started ${t.dependency_ready} dependent action${t.dependency_ready > 1 ? "s" : ""} as soon as the required input was ready (▲), instead of waiting for an unrelated observation to be published.`);
        if (base(b.method) === "raw" && bt.model_requests > t.model_requests) lines.push(`Raw bypasses the scheduler and issues one tool call per model turn (${bt.model_requests} model requests vs ${t.model_requests}).`);
        if (t.queue_wait_seconds > 0.02 && t.queue_wait_seconds > bt.queue_wait_seconds) {
          const queued = (t.tools || []).filter((x) => x.queue_wait > 0.02); const capacity = (t.capacities || {})[queued[0]?.pool];
          lines.push(`In ${name}, requests waited ${ms(t.queue_wait_seconds)} in the scheduler queue for a shared service (${queued[0]?.label.split(" · ")[0] || "tool"}${capacity ? `, recorded capacity ${capacity}` : ""}).`
            + (base(b.method) === "raw" ? ` ${bname} bypasses the scheduler, so its requests went to the service directly${bt.overlapping_tool_pairs ? ` (${bt.overlapping_tool_pairs} overlapping pair${bt.overlapping_tool_pairs > 1 ? "s" : ""})` : ""}.` : ""));
        }
        if (bt.queue_wait_seconds > 0.02 && bt.queue_wait_seconds > t.queue_wait_seconds) lines.push(`In ${bname}, ready operations waited ${ms(bt.queue_wait_seconds)} for their turn in the scheduler queue.`);
        if (t.speculative?.SPECULATIVE_RESULT_ADOPTED) lines.push(`${name} started the alternative branch before the primary branch finished; when the primary failed, the speculative result was adopted (★) instead of starting the fallback from scratch.`);
        if (t.speculative?.SPECULATIVE_TASK_CANCEL_REQUESTED) {
          const wasted = (t.tools || []).filter((x) => x.speculative && (t.markers || []).some((m) => m.kind === "SPECULATIVE_TASK_CANCEL_REQUESTED" && m.action === x.action));
          lines.push(`${name}'s speculative alternative was not needed: cancellation was requested (✕), but the call was already running, so ${wasted.length || 1} tool call${wasted.length > 1 ? "s were" : " was"} wasted.`);
        }
        if (t.planning_seconds > 0.001 && t.planning_seconds > bt.planning_seconds) lines.push(`${name} spent ${ms(t.planning_seconds)} on Monte Carlo plan evaluation (${(t.planning || []).map((p) => (p.rollouts || 0).toLocaleString()).join(" + ")} rollouts) before dispatching.`);
      } else {
        lines.push(`Different trajectories: ${bname} made ${bt.model_requests} model requests and ${bt.physical_tool_calls} tool calls; ${name} made ${t.model_requests} and ${t.physical_tool_calls}. The latency difference reflects different work, not a fixed-workload scheduler speed-up.`);
        if ((t.workers || []).length > (bt.workers || []).length) lines.push(`With ${(t.workers || []).length} workers the coordinator ran parallel investigations, which adds work rather than removing it.`);
        const queued = (t.tools || []).filter((x) => x.queue_wait > 0.05);
        if (queued.length) {
          const tool = queued[0].label.split(" · ")[0];
          const capacity = (t.capacities || {})[queued[0].pool];
          lines.push(`Workers needed the same ${tool} service${capacity ? ` (recorded scheduler capacity: ${capacity} request${capacity > 1 ? "s" : ""} at a time)` : ""}: `
            + `${queued.length} request${queued.length > 1 ? "s" : ""} waited ${ms(queued.reduce((s, x) => s + x.queue_wait, 0))} in its queue.`);
        }
        if (t.overlapping_tool_pairs > bt.overlapping_tool_pairs) lines.push(`${t.overlapping_tool_pairs} pair${t.overlapping_tool_pairs > 1 ? "s" : ""} of tool calls overlapped in ${name}${(t.workers || []).length > 1 ? " (across workers)" : ""}.`);
      }
      if (A.data.evaluator) {
        const vb = verdict(bt.evaluation); const vr = verdict(t.evaluation);
        if (vb !== null && vr !== null && vb !== vr) lines.push(`Correctness differs: ${bname} is ${vb ? "correct" : "incorrect"}, ${name} is ${vr ? "correct" : "incorrect"} (replayed runs).`);
      }
    }
    if (!lines.length) lines.push("The recorded runs executed the same operations in the same order; no scheduling difference is visible here.");
    return lines;
  }

  function renderExplanation() {
    const box = el("div", "adv-why");
    box.append(el("p", "adv-why-label", "Why — researcher explanation computed from the recorded events (not model output)"));
    const list = el("ul"); for (const line of explanation()) list.append(el("li", "", line)); box.append(list);
    return box;
  }

  // ---- findings, evidence, answer -----------------------------------------------------------
  function renderBottom() {
    const bottom = el("section", "adv-bottom");
    const findings = el("div", "adv-card"); findings.id = "adv-findings";
    const measured = el("div", "adv-card"); measured.id = "adv-measured";
    const answer = el("div", "adv-card"); answer.id = "adv-answer";
    bottom.append(findings, measured, answer);
    if (A.mode !== "live" && A.data) fillMeasured(measured);
    return bottom;
  }
  const updateFindings = () => { const f = $("#adv-findings"); if (f) fillFindings(f); };
  const updateAnswers = () => { const a = $("#adv-answer"); if (a) fillAnswer(a); };

  function focusRun() { return A.mode === "live" ? (A.live?.timeline ? {method: A.live.method, timeline: A.live.timeline, recorded: {}} : null) : driving(); }

  function fillMeasured(host) {
    const comparison = comparisonOf(); const runs = A.data.runs; const fixed = comparison.comparison_type === "fixed_workload";
    host.replaceChildren(el("h3", "adv-h", "Measured result"));
    const list = el("div", "adv-measured-list");
    runs.forEach((r) => {
      const trials = r.recorded.trials || r.recorded.runs?.length || 1;
      const row = el("div", "adv-measured-row");
      row.append(el("span", "", label(r.method)), el("strong", "", ms(r.recorded.answer_ready_mean)), el("span", "adv-stat-note", trials > 1 ? `mean of ${trials}` : "1 run"));
      list.append(row);
    });
    host.append(list);
    if (fixed && runs.length > 1) {
      const ratio = runs[0].recorded.answer_ready_mean / runs[1].recorded.answer_ready_mean;
      host.append(el("p", `adv-speedup ${ratio >= 1 ? "faster" : "slower"}`, ratio >= 1 ? `${label(runs[1].method)}: ${ratio.toFixed(2)}× faster than ${label(runs[0].method)}`
        : `${label(runs[1].method)}: ${(1 / ratio).toFixed(2)}× slower than ${label(runs[0].method)}`));
    } else if (runs.length > 1 && A.demo.session && runs[0].recorded.answer_ready_mean && runs[1].recorded.answer_ready_mean) {
      const ratio = runs[0].recorded.answer_ready_mean / runs[1].recorded.answer_ready_mean;
      host.append(el("p", `adv-speedup ${ratio >= 1 ? "faster" : "slower"}`, `${label(runs[1].method)}: ${ratio >= 1 ? `${ratio.toFixed(2)}× faster` : `${(1 / ratio).toFixed(2)}× slower`} than the original`),
        el("p", "adv-note", "The model chose different actions in these runs; part of the difference is different work."));
    } else if (runs.length > 1) host.append(el("p", "adv-note", "Natural runs did different work: no scheduler speed-up is claimed."));
    if (comparison.fastest_measured) host.append(el("p", "adv-note", `Fastest measured: ${label(comparison.fastest_measured)}. Details in Performance comparison.`));
  }

  function condensedSteps(timeline) {
    const steps = []; const now = A.mode === "live" ? Infinity : A.t; const done = complete();
    for (const step of timeline.steps || []) {
      if (step.at > now + 1e-9 && !done) continue;
      if (["plan", "speculative_task_admitted"].includes(step.kind)) continue;  // shown in the framework and timeline
      const prev = steps.at(-1);
      const family = (s) => (s.kind === "tool_failed" || /code raised an error/.test(s.text) ? `fail:${timeline.tools[s.tool]?.tool}` : null);
      if (prev && family(step) && family(prev) === family(step)) { prev.count = (prev.count || 1) + 1; prev.tool = step.tool; continue; }
      steps.push({...step});
    }
    return steps;
  }

  function fillFindings(host) {
    const run = focusRun(); if (!run) { host.replaceChildren(); return; }
    host.replaceChildren(el("h3", "adv-h", "Key findings"), el("p", "adv-sub", `${label(run.method)} · recorded actions and results · click to jump there`));
    const list = el("ol", "adv-steps");
    for (const s of condensedSteps(run.timeline)) {
      const li = el("li", `step ${s.kind}${s.tool === A.selectedTool && s.tool !== undefined ? " selected" : ""}`);
      const text = s.count ? `${s.text.replace(/: code raised an error.*$/, "")}: ${s.count} attempts raised errors before it succeeded or moved on` : s.text;
      li.append(el("span", "adv-step-time", secs(s.at, s.at < 10 ? 2 : 0)), el("span", "adv-step-text", text));
      li.tabIndex = 0; li.dataset.at = String(s.at);
      li.onclick = () => {
        if (s.tool !== undefined) A.selectedTool = s.tool;
        if (A.mode !== "live") { stopPlayback(); seekT(s.at); updateAll(true); } else fillLiveDrawer();
      };
      list.append(li);
    }
    if (!list.children.length) list.append(el("li", "adv-empty", "No findings yet at this replay position."));
    host.append(list);
    const all = el("button", "quiet adv-all", `Show all ${run.timeline.event_count} events (Technical View)`); all.type = "button";
    all.onclick = () => openTechnical(run.timeline.run_id);
    host.append(all);
    list.scrollTop = list.scrollHeight;  // newest step in view without scrolling the page
  }

  async function openTechnical(runId) {
    stopPlayback(); setView("technical");
    const choose = $("#run-select");
    if (![...choose.options].some((o) => o.value === runId)) await refreshRunList().catch(() => {});
    state.pendingRun = null; choose.value = runId;
    await loadRun(runId);
    document.querySelector("#answer-strip")?.scrollIntoView({block: "start"});
  }

  /** The tool call whose evidence is shown: the user's selection, else the newest observation visible now. */
  function currentTool(run) {
    const t = run.timeline; const tools = t.tools || [];
    if (A.selectedTool !== null && A.selectedTool !== undefined) {
      const chosen = tools.find((x) => x.index === A.selectedTool);
      if (chosen && (complete() || (chosen.observed_at ?? chosen.end) <= A.t + 1e-9 || chosen.start <= A.t)) return chosen;
    }
    const now = A.mode === "live" ? Infinity : A.t;
    const seen = tools.filter((x) => (x.observed_at ?? x.end) <= now + 1e-9).sort((a, b) => (a.observed_at ?? a.end) - (b.observed_at ?? b.end));
    return seen.at(-1) || null;
  }

  function updateDrawer() {
    const host = $("#adv-drawer"); const run = driving(); if (!host || !run) return;
    fillEvidence(host, run, {title: "Current evidence"});
    const perf = $("#adv-perf-evidence"); if (perf) fillEvidence(perf, run, {title: "Selected operation"});
  }

  function fillEvidence(host, run, {title}) {
    const t = run.timeline;
    const tool = currentTool(run);
    const key = `${t.run_id}|${tool?.index}|${A.selectedNode}|${complete()}|${tool ? (tool.observed_at ?? tool.end) <= (A.mode === "live" ? Infinity : A.t) : ""}`;
    if (host.dataset.key === key) return;  // unchanged: keep images and open <details> as they are
    host.dataset.key = key;
    for (const img of host.querySelectorAll("img")) img.removeAttribute("src");
    host.replaceChildren(el("h3", "adv-h", title));
    if (A.selectedNode) host.append(nodeActivity(run, A.selectedNode));
    if (!tool) { host.append(el("p", "muted", "No tool result has returned yet at this replay position.")); }
    else {
      const returned = complete() || (tool.observed_at ?? tool.end) <= (A.mode === "live" ? Infinity : A.t) + 1e-9;
      host.append(el("p", "adv-sub", `${agentName(tool.agent)} · ${tool.label} · ran ${secs(tool.start, 2)} → ${secs(tool.end, 2)}${tool.observed_at ? ` · observed ${secs(tool.observed_at, 2)}` : ""}${tool.speculative ? " · speculative" : ""}`));
      if (!returned) host.append(el("p", "muted", "Running — its result is not visible to the agent yet."));
      else {
        const figure = evidenceFigure(t, tool); if (figure) host.append(figure);
        host.append(el("p", "adv-evidence-text", tool.summary || "No result was recorded for this call."));
        if (tool.sources?.length) {
          const list = el("ol", "adv-sources");
          tool.sources.slice(0, 3).forEach((s) => { const li = el("li"); const a = el("a", "", s.title); a.href = s.url; a.target = "_blank"; a.rel = "noopener noreferrer"; li.append(a, el("span", "muted", ` · ${s.site}`)); list.append(li); });
          host.append(list);
          if (tool.sources.length > 3) {
            const more = el("details", "adv-more"); more.append(el("summary", "", `${tool.sources.length - 3} more source(s)`));
            const rest = el("ol", "adv-sources"); tool.sources.slice(3).forEach((s) => rest.append(el("li", "", `${s.title} · ${s.site}`))); more.append(rest); host.append(more);
          }
        }
      }
    }
    if ((t.planning || []).length || (t.branches || []).length > 1) host.append(decisionFlow(t));
  }

  /** Tool boxes from the recorded output drawn on the unchanged input image; dataset marks stay as they are. */
  function evidenceFigure(t, tool) {
    const inputs = t.inputs || [];
    if (tool.boxes?.length && tool.input_index && inputs[tool.input_index - 1] && tool.image_size?.[0]) {
      const fig = el("figure", "adv-evidence-img adv-with-boxes");
      const frame = el("div", "adv-overlay-frame");
      const img = el("img"); img.alt = `Input image ${tool.input_index} with the grounding tool's boxes`;
      attachImage(img, t.run_id, inputs[tool.input_index - 1]);
      const [w, h] = tool.image_size;
      const svg = svgNode("svg", {viewBox: `0 0 ${w} ${h}`, preserveAspectRatio: "none", class: "adv-overlay"});
      for (const [x1, y1, x2, y2] of tool.boxes) svg.append(svgNode("rect", {x: x1, y: y1, width: Math.max(1, x2 - x1), height: Math.max(1, y2 - y1), class: "adv-toolbox"}));
      frame.append(img, svg);
      fig.append(frame, el("figcaption", "", `Original input image ${tool.input_index}${inputs.length > 1 ? ` of ${inputs.length}` : ""}. Dashed magenta: ${tool.boxes.length} box(es) returned by the grounding tool (recorded coordinates). Any other coloured marks are part of the input image (dataset annotations), not tool output. No reference overlay is shown.`));
      if (tool.artifacts?.length) {
        const more = el("details", "adv-more"); more.append(el("summary", "", "Tool's own rendered output"));
        const own = el("img"); own.alt = "Grounding tool rendering"; attachImage(own, t.run_id, tool.artifacts.at(-1)); more.append(own); fig.append(more);
      }
      return fig;
    }
    if (tool.artifacts?.length) {
      const fig = el("figure", "adv-evidence-img"); const img = el("img"); img.alt = `${tool.label} output`;
      attachImage(img, t.run_id, tool.artifacts.at(-1));
      const what = /^Crop/.test(tool.label) ? "Crop produced by the tool" : /^Depth/.test(tool.label) ? "Depth map produced by the tool"
        : /^Camera/.test(tool.label) ? "Camera trajectory rendered by the tool" : "Image produced by the tool";
      fig.append(img, el("figcaption", "", what)); return fig;
    }
    return null;
  }

  function nodeActivity(run, id) {
    const t = run.timeline; const now = A.mode === "live" ? Infinity : A.t;
    const box = el("div", "adv-node-activity");
    const items = [];
    if (id.startsWith("tool:")) {
      const name = id.slice(5);
      for (const x of (t.tools || []).filter((y) => y.tool === name && y.start <= now)) items.push(`${secs(x.start, 2)} ${agentName(x.agent)} · ${x.label}${x.queue_wait > 0.002 ? ` · waited ${secs(x.queue_wait, 2)}` : ""}${(x.observed_at ?? x.end) <= now ? ` → ${x.summary || "returned"}` : " → running"}`);
      box.append(el("h4", "adv-h4", `${window.StudioAdvisorFlow.toolName(name)} · recorded calls so far`));
    } else {
      const agent = id.replace(/^w:/, "");
      for (const f of (t.flow || []).filter((y) => (y.agent === agent || y.to === agent) && y.at <= now && ["tool_request", "observation", "message", "plan_request", "agent_status", "coordinator", "final"].includes(y.type) && !y.plan_action)) {
        items.push(`${secs(f.at, 2)} ${f.type === "message" ? `${agentName(f.agent)} → ${agentName(f.to)}: ${f.message.replaceAll("_", " ")}` : f.type === "observation" ? `observed ${f.summary || "result"}` : f.label || f.text || f.status || f.type}`);
      }
      box.append(el("h4", "adv-h4", `${agentName(agent)} · recorded activity so far`));
    }
    const list = el("ol", "adv-node-list"); for (const line of items.slice(-8)) list.append(el("li", "", line));
    if (!items.length) list.append(el("li", "muted", "Nothing recorded yet."));
    const close = el("button", "quiet", "Close"); close.type = "button"; close.onclick = () => { A.selectedNode = null; A.mode === "live" ? fillLiveDrawer() : updateDrawer(); };
    box.append(list, close); return box;
  }

  function showInput(runId, artifact, i, n) {
    const host = $("#adv-drawer"); if (!host || !runId) return;
    host.dataset.key = "";
    host.replaceChildren(el("h3", "adv-h", "Input image"), el("p", "adv-sub", n > 1 ? `Image ${i + 1} of ${n} (original input, unchanged)` : "Original input, unchanged"));
    const fig = el("figure", "adv-evidence-img"); const img = el("img"); img.alt = `Input image ${i + 1}`;
    attachImage(img, runId, artifact); fig.append(img); host.append(fig);
    if (A.tab !== "flow") setTab("flow");
  }

  function fillAnswer(host) {
    host.replaceChildren(el("h3", "adv-h", "Final answer"));
    const runs = A.mode === "live" ? (A.live?.timeline ? [{method: A.live.method, timeline: A.live.timeline, recorded: {}}] : []) : (A.data?.runs || []);
    const now = A.mode === "live" ? Infinity : A.t;
    for (const r of runs) {
      const t = r.timeline;
      const row = el("div", "adv-answer-row");
      row.append(el("span", "adv-answer-method", label(r.method)));
      const ready = t.answer_ready_at !== null && t.answer_ready_at !== undefined && (complete() || now >= t.answer_ready_at);
      row.append(el("strong", "adv-answer-value", ready ? String(t.final_answer ?? "—") : "—"));
      if (ready && complete()) {
        if (A.mode === "live" ? A.live?.evaluator : A.data?.evaluator) {
          const v = verdict(t.evaluation);
          row.append(el("span", `adv-eval ${v === true ? "ok" : v === false ? "bad" : ""}`, v === true ? "Correct" : v === false ? "Incorrect" : "Not evaluated"));
        } else row.append(el("span", "adv-eval", "Evaluation shown to evaluators"));
      } else row.append(el("span", "adv-eval pending", ready ? "replay in progress" : "not yet answered"));
      host.append(row);
    }
    const comparison = comparisonOf();
    if (comparison) host.append(el("p", "adv-sub", `Evidence: ${EVIDENCE[comparison.evidence] || comparison.evidence}`));
    if (A.demo?.selection && A.item.key === "multiagent") host.append(el("p", "adv-note",
      `Disclosed attempts: ${A.demo.selection.attempts.map((x) => `${x.dataset} ${x.sample}${A.data?.evaluator ? (x.correct ? " (correct)" : x.correct === false ? " (incorrect, not used)" : "") : ""}`).join("; ")}.`));
  }

  function renderAllResults() {
    const comparison = comparisonOf();
    const box = el("details", "adv-allresults");
    box.append(el("summary", "", A.demo.session ? "All runs in this live session" : "All recorded methodologies for this example"));
    const table = el("table", "bench-table");
    const head = el("tr"); for (const h of ["Methodology", "Trials", "Mean answer-ready", "Tool calls", "Overlap", "Speculation", "Run IDs"]) head.append(el("th", "", h));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    for (const key of A.demo.session ? A.methods : [...new Set([...Object.keys(A.manifest.methods), ...Object.keys(comparison.recorded)])]) {
      const rec = comparison.recorded[key]; const first = rec?.runs?.[0];
      const tr = el("tr"); if (!rec) tr.classList.add("unrecorded");
      for (const v of [label(key), rec ? rec.trials : "not recorded", rec ? `${ms(rec.answer_ready_mean)}${rec.answer_ready_sd ? ` ± ${ms(rec.answer_ready_sd)}` : ""}` : "—",
        first ? first.physical_tool_calls : "—", first ? first.overlapping_tool_pairs : "—",
        first ? `${first.speculative?.SPECULATIVE_TASK_ADMITTED || 0} started · ${first.speculative?.SPECULATIVE_RESULT_ADOPTED || 0} adopted · ${first.speculative?.SPECULATIVE_TASK_CANCEL_REQUESTED || 0} cancelled` : "—",
        rec ? rec.runs.map((x) => x.run_id).join(", ") : "—"]) tr.append(el("td", "", String(v)));
      body.append(tr);
    }
    table.append(body); box.append(table);
    if (comparison.note) box.append(el("p", "adv-note", comparison.note));
    if (A.demo.limitation) box.append(el("p", "adv-note", `Limitation: ${A.demo.limitation}`));
    return box;
  }

  // ---- Monte Carlo -----------------------------------------------------------------------------
  function renderMonteCarlo() {
    const mc = A.manifest.montecarlo; const ref = mc.reference;
    const section = el("section", "adv-mc");
    const rows = ref.rows.filter((r) => r.processes > 0);
    const best = rows.reduce((a, b) => ((b.speedup_vs_in_process || 0) > (a.speedup_vs_in_process || 0) ? b : a), rows[0]);
    const inproc = ref.rows.find((r) => r.processes === 0);
    const intro = el("div", "adv-mc-head");
    intro.append(el("p", "adv-eyebrow", "Multicore Monte Carlo plan evaluation"),
      el("p", "adv-obj-text", ITEMS[2].objective),
      el("span", "adv-badge evidence", "SYNTHETIC — CPU benchmark (historical strong-scaling experiment)"));
    section.append(intro);
    const body = el("div", "adv-mc-body");
    body.append(scalingChart(rows));
    const facts = el("div", "adv-mc-facts");
    const big = el("div", "adv-stat focus"); big.append(el("span", "adv-stat-method", `${best.processes} warm CPU processes`),
      el("strong", "adv-stat-value", `${best.speedup_vs_in_process.toFixed(2)}×`), el("span", "adv-stat-note", `vs in-process evaluation · ${Math.round((best.efficiency || 0) * 100)}% parallel efficiency`));
    facts.append(big);
    const dl = el("dl", "adv-dl");
    const add = (k, v) => dl.append(el("dt", "", k), el("dd", "", v));
    add("Fixed workload", `${ref.candidates} candidate plans × ${ref.rollouts_per_candidate.toLocaleString()} rollouts = ${(ref.candidates * ref.rollouts_per_candidate).toLocaleString()} per process count`);
    add("Wall time", `${secs(inproc?.wall_mean)} in-process → ${secs(best.wall_mean, 2)} with ${best.processes} processes`);
    add("Numerical agreement", rows.every((r) => r.identical_estimates) ? "identical estimates and selected plan at every process count" : "estimates differ — see table");
    add("Planning overhead", `process-pool start-up ${secs(best.cold_start_seconds, 2)} (paid once; warm pools reused)`);
    add("When it is used", "the measured gate keeps small decisions (e.g. 2 candidates) in-process, where a pool would cost more than it saves");
    facts.append(dl);
    body.append(facts); section.append(body);
    const table = el("details", "adv-allresults");
    table.append(el("summary", "", "Process timing table (historical 300,000-rollout experiment)"), mcTable(ref.rows));
    section.append(table);
    if (mc.fresh_verification) {
      const fv = mc.fresh_verification; const total = fv.candidates * fv.rollouts_per_candidate;
      const same = total === ref.candidates * ref.rollouts_per_candidate;
      const top = fv.rows.reduce((a, b) => (b.processes > a.processes ? b : a), fv.rows[0]);
      const one = fv.rows.find((r) => r.processes === 1);
      const fresh = el("details", "adv-allresults");
      fresh.append(el("summary", "", same
        ? `Fresh re-measurement of the same ${total.toLocaleString()}-rollout workload (latest verifier run) — kept separate from the historical curve`
        : `Fresh small-workload verification (${total.toLocaleString()} rollouts) — a different workload, not combined with the curve above`),
      mcTable(fv.rows),
      el("p", "adv-note", `${top.processes} processes: ${(top.speedup_vs_in_process || 0).toFixed(2)}× vs in-process`
        + `${one ? `, ${(one.wall_mean / top.wall_mean).toFixed(2)}× vs one pooled process` : ""}; ${top.trials || 1} trial(s) per count; `
        + `in-process baseline ${secs(fv.rows.find((r) => r.processes === 0)?.wall_mean)} in this run vs ${secs(inproc?.wall_mean)} historically, so the ratios are not directly comparable. Source: ${fv.path}`));
      section.append(fresh);
    }
    return section;
  }

  function mcTable(rows) {
    const table = el("table", "bench-table");
    const head = el("tr"); for (const h of ["Processes", "Mode", "Rollouts", "Wall s (mean ± sd)", "Speed-up", "Efficiency", "Pool start-up s", "Identical estimates"]) head.append(el("th", "", h));
    table.append(el("thead")); table.tHead.append(head);
    const body = el("tbody");
    for (const r of rows) {
      const tr = el("tr");
      for (const v of [r.processes || "in-process", r.mode, (r.rollouts_total || 0).toLocaleString(), `${(r.wall_mean || 0).toFixed(3)} ± ${(r.wall_sd || 0).toFixed(3)}`,
        `${(r.speedup_vs_in_process || 0).toFixed(2)}×`, r.efficiency === null || r.efficiency === undefined ? "—" : `${Math.round(r.efficiency * 100)}%`,
        r.cold_start_seconds === null || r.cold_start_seconds === undefined ? "—" : r.cold_start_seconds.toFixed(3), r.identical_estimates ? "yes" : "no"]) tr.append(el("td", "", String(v)));
      body.append(tr);
    }
    table.append(body); return table;
  }

  function scalingChart(rows) {
    const width = 760, height = 400, left = 64, right = 24, top = 24, bottom = 56;
    const procs = rows.map((r) => r.processes);
    const maxP = Math.max(...procs); const maxS = Math.max(maxP, ...rows.map((r) => r.speedup_vs_in_process || 0));
    const lx = (p) => left + (Math.log2(p) / Math.log2(maxP)) * (width - left - right);
    const y = (s) => height - bottom - (s / maxS) * (height - top - bottom);
    const svg = svgNode("svg", {viewBox: `0 0 ${width} ${height}`, class: "adv-scaling", role: "img", "aria-label": "Measured and ideal speed-up versus CPU processes"});
    for (let s = 0; s <= maxS; s += 4) {
      svg.append(svgNode("line", {x1: left, x2: width - right, y1: y(s), y2: y(s), class: "adv-grid"}));
      svg.append(svgNode("text", {x: left - 8, y: y(s) + 4, class: "adv-tick", "text-anchor": "end"}, `${s}×`));
    }
    svg.append(svgNode("polyline", {points: procs.map((p) => `${lx(p)},${y(p)}`).join(" "), class: "adv-ideal"}));
    svg.append(svgNode("polyline", {points: rows.map((r) => `${lx(r.processes)},${y(r.speedup_vs_in_process)}`).join(" "), class: "adv-measured"}));
    for (const r of rows) {
      svg.append(titled(svgNode("circle", {cx: lx(r.processes), cy: y(r.speedup_vs_in_process), r: 6, class: "adv-point"}), `${r.processes} processes: ${r.speedup_vs_in_process.toFixed(2)}× (${r.wall_mean.toFixed(2)} s)`));
      svg.append(svgNode("text", {x: lx(r.processes), y: y(r.speedup_vs_in_process) - 12, class: "adv-point-label", "text-anchor": "middle"}, `${r.speedup_vs_in_process.toFixed(1)}×`));
      svg.append(svgNode("text", {x: lx(r.processes), y: height - bottom + 20, class: "adv-tick", "text-anchor": "middle"}, String(r.processes)));
    }
    svg.append(svgNode("text", {x: (width + left) / 2, y: height - 12, class: "adv-axis-title", "text-anchor": "middle"}, "CPU processes (warm pool)"));
    svg.append(svgNode("text", {x: width - right, y: y(maxP) - 6, class: "adv-ideal-label", "text-anchor": "end"}, "ideal linear"));
    svg.append(svgNode("text", {x: 16, y: top + (height - top - bottom) / 2, class: "adv-axis-title", "text-anchor": "middle", transform: `rotate(-90 16 ${top + (height - top - bottom) / 2})`}, "speed-up vs in-process"));
    return svg;
  }

  // ---- live ----------------------------------------------------------------------------------
  // The page is built once; each poll updates the framework, timeline and cards in place, so open
  // menus, expanded details and the selected run survive. Signals animate when their events arrive.
  function startLive() { A.live = null; A.liveRuns = null; A.arrivals = new Map(); render(); pollLive(); }
  function stopLive() { if (A.liveTimer) clearTimeout(A.liveTimer); A.liveTimer = null; if (A.liveRaf) cancelAnimationFrame(A.liveRaf); A.liveRaf = null; }

  function liveCommand() {
    const demo = A.demo;
    if (demo.session) return demo.session.command;
    const focus = base(A.methods[A.focus] || "");
    const method = A.manifest.methods[focus] ? focus : "e5-further";
    return `bash scripts/demos/0${demo.id}_${demo.key.replace(/-/g, "_")}.sh --live --method ${method}${Object.keys(demo.comparisons).length > 1 ? ` --kind ${A.kind}` : ""}${demo.id === 5 ? " --workers 2" : ""}`;
  }

  function renderLiveBody() {
    const pane = $("#adv-pane-flow"); if (!pane) return;
    const box = el("div", "adv-live"); box.id = "adv-live";
    box.append(el("p", "adv-why-label", A.demo.session
      ? `Live comparison ${A.demo.session.id}: ${A.demo.session.method_label} and the original run now, one after the other`
      : "Live execution — start it in a terminal; the browser never executes commands"));
    const area = el("textarea"); area.readOnly = true; area.rows = 1; area.value = liveCommand(); area.id = "adv-live-command"; box.append(area);
    if (A.demo.session) {
      const progress = el("p", "adv-note"); progress.id = "adv-session-progress"; box.append(progress);
      const go = el("button", "adv-rbtn hidden", "Compare with the original →"); go.type = "button"; go.id = "adv-live-compare";
      go.onclick = () => selectSession(A.demo.session.id, {tab: "performance", follow: A.followNewest});
      box.append(go);
      sessionProgress();
    } else box.append(el("p", "adv-note", `Needs: ${(A.demo.services?.live || []).join(", ") || "no services (deterministic fixture)"}. Check with: bash scripts/advisor_demo.sh --check. A failed live run is kept; the recorded replay stays available.`));
    const pick = el("label", "adv-select"); pick.id = "adv-live-pick"; pick.append(el("span", "", "Live run"));
    const choose = el("select"); choose.id = "adv-live-select"; choose.onchange = () => { A.liveChoice = choose.value; A.live = null; A.selectedTool = null; A.arrivals = new Map(); pollLive(); };
    pick.append(choose); box.append(pick);
    pane.prepend(box);
    $("#adv-pane-performance")?.replaceChildren(el("div", "adv-timelines", ""));
    $("#adv-pane-performance").firstChild.id = "adv-timelines";
    $("#adv-flow-host").replaceChildren(el("p", "muted", A.demo.session ? "Waiting for the first run of this session to record its first event…"
      : "Waiting for a live run of this example. Start one with the command above; it appears here automatically."));
  }

  async function pollLive() {
    if (A.liveTimer) clearTimeout(A.liveTimer); A.liveTimer = null;
    if (A.mode !== "live" || !A.demo) return;
    const token = A.token;
    try {
      // /api/runs is ordered newest first (by creation time).
      const runs = (await (await api("/api/runs")).json()).runs || [];
      const prefix = A.demo.livePrefix || `live_demo${A.demo.id}_`;
      if (A.demo.session) await refreshSession(token);
      const live = runs.filter((r) => String(r.run_id).startsWith(prefix)).map((r) => r.run_id);
      if (token !== A.token || A.mode !== "live") return;
      if (JSON.stringify(live) !== JSON.stringify(A.liveRuns || [])) {
        A.liveRuns = live;
        const choose = $("#adv-live-select");
        // Follow the newest live run unless the presenter picked one explicitly.
        if (choose) { choose.replaceChildren(...live.map((id) => new Option(id, id))); choose.value = A.liveChoice && live.includes(A.liveChoice) ? A.liveChoice : live[0] || ""; }
      }
      const chosen = A.liveChoice && live.includes(A.liveChoice) ? A.liveChoice : live[0];
      // A finished run is re-read until its evaluation is attached (written just after completion), at most ~60 s.
      const evaluated = !A.live?.evaluator || verdict(A.live?.timeline?.evaluation) !== null || (A.live?.settledPolls || 0) >= 60;
      const settled = A.live && A.live.run_id === chosen && TERMINAL.includes(A.live.timeline?.status) && evaluated;
      if (A.live && A.live.run_id === chosen && TERMINAL.includes(A.live.timeline?.status)) A.live.settledPolls = (A.live.settledPolls || 0) + 1;
      if (chosen && !settled) {
        const data = await (await api(`/api/demos/timelines?runs=${encodeURIComponent(chosen)}`, {evaluator: true})).json();
        if (token !== A.token || A.mode !== "live") return;
        const method = A.demo.liveMethods?.[chosen] || (chosen.match(/^live_demo\d+_(.+?)_w\d+_/) || [])[1] || "e5-further";
        const fresh = A.live?.run_id !== chosen;
        A.live = {run_id: chosen, method, timeline: data.timelines[0], evaluator: data.evaluator, settledPolls: fresh ? 0 : A.live.settledPolls || 0};
        updateLive(fresh);
      }
      A.liveTimer = setTimeout(pollLive, 1000);
    } catch (error) {
      if (token === A.token) A.liveTimer = setTimeout(pollLive, 4000);
    }
  }

  function updateLive(fresh) {
    const t = A.live.timeline; const host = $("#adv-flow-host"); if (!host) return;
    if (!t || t.available === false) { host.replaceChildren(el("p", "adv-sub", `${A.live.run_id} · started · waiting for its first recorded events…`)); return; }
    const run = {method: A.live.method, timeline: t, recorded: {trials: 1, runs: [{run_id: t.run_id}]}};
    const shape = JSON.stringify([t.workers, [...new Set((t.tools || []).map((x) => x.tool))].sort(), (t.flow || []).filter((f) => f.type === "tool_request").map((f) => f.tool).sort()]);
    if (fresh || !A.framework || A.liveShape !== shape) {
      A.liveShape = shape;
      A.framework = new window.StudioAdvisorFlow.Framework(host, run, frameworkOptions(run));
      if (fresh) for (const s of A.framework.signals) A.arrivals.set(`${s.path}@${s.at}`, -1e9);  // already happened before we connected
    } else { A.framework.run = run; A.framework.t = t; A.framework.prepare(); }
    // New signals animate from the moment they arrive, in their recorded order.
    let stagger = 0; const now = performance.now() / 1000;
    for (const s of A.framework.signals) { const key = `${s.path}@${s.at}`; if (!A.arrivals.has(key)) { A.arrivals.set(key, now + stagger); stagger += 0.12; } }
    const strip = $("#adv-flow-timeline"); const perf = $("#adv-timelines"); const scale = scaleOf([run]);
    if (strip) strip.replaceChildren(timelineBlock(run, 0, lanePlan([run]), scale, true), legend([run]));
    if (A.liveIntro !== t.run_id && t.question) { A.liveIntro = t.run_id; const intro = $(".adv-intro"); if (intro) intro.replaceWith(renderIntro()); }
    if (perf && A.demo.session) renderSessionPerf(run);
    else if (perf) perf.replaceChildren(timelineBlock(run, 0, lanePlan([run]), scale, true));
    const terminal = TERMINAL.includes(t.status);
    const nowLine = $("#adv-now"); if (nowLine) nowLine.textContent = `${A.live.run_id} · ${t.status || "RUNNING"}${terminal ? "" : " · updating every second"} · latest event at ${secs(t.duration, 1)}`;
    updateFindings(); updateAnswers(); fillLiveDrawer();
    animateLive();
  }

  /** Session progress, refreshed every poll: which runs finished, which is running, which is next. */
  async function refreshSession(token) {
    try {
      const sessions = (await (await api("/api/demos/sessions", {evaluator: true})).json()).sessions || [];
      if (token !== A.token || !A.demo?.session) return;
      A.sessions = sessions;
      const fresh = sessions.find((s) => s.id === A.demo.session.id);
      if (fresh) { const keep = {methods: A.methods, focus: A.focus}; useSession(fresh); Object.assign(A, keep); }
      // Finished runs of this session are fetched once and shown next to the running one.
      const done = A.demo.session.runs.filter((r) => TERMINAL.includes(r.status) && r.status !== "CANCELLED" && !A.liveDone.has(r.run_id) && r.run_id !== A.live?.run_id);
      if (done.length) {
        const data = await (await api(`/api/demos/timelines?runs=${encodeURIComponent(done.map((r) => r.run_id).join(","))}`, {evaluator: true})).json();
        if (token !== A.token) return;
        done.forEach((r, i) => A.liveDone.set(r.run_id, data.timelines[i]));
        if (A.live?.timeline) renderSessionPerf({method: A.live.method, timeline: A.live.timeline, recorded: {}});
      }
      sessionProgress();
    } catch (error) { console.error(error); }
  }

  function sessionProgress() {
    const s = A.demo?.session; const host = $("#adv-session-progress"); if (!s || !host) return;
    host.textContent = s.runs.map((r) => `${label(r.method)}${s.trials > 1 ? ` (trial ${r.trial})` : ""}: ${r.status === "PENDING" ? "waiting its turn" : r.status.toLowerCase()}`).join(" → ")
      + (s.status === "FINISHED" ? " · all runs finished and scored" : "");
    $("#adv-live-compare")?.classList.toggle("hidden", s.status !== "FINISHED");
  }

  function renderSessionPerf(current) {
    const perf = $("#adv-timelines"); const s = A.demo?.session; if (!perf || !s) return;
    const runs = s.runs.map((r) => r.run_id === current.timeline?.run_id ? current
      : A.liveDone.has(r.run_id) ? {method: r.method, timeline: A.liveDone.get(r.run_id), recorded: {}} : null).filter((r) => r && r.timeline?.available !== false);
    if (!runs.length) return;
    const plan = lanePlan(runs); const scale = scaleOf(runs);
    perf.replaceChildren(el("p", "adv-sub", "Live session so far, on one shared time scale (finished runs and the running one)."),
      ...runs.map((r, i) => timelineBlock(r, i, plan, scale, i === runs.length - 1)), legend(runs));
  }

  function animateLive() {
    if (A.liveRaf) cancelAnimationFrame(A.liveRaf);
    const token = A.token;
    const frame = () => {
      if (A.mode !== "live" || token !== A.token || !A.framework || !A.live) return;
      const now = performance.now() / 1000; const t = A.live.timeline;
      const terminal = TERMINAL.includes(t.status);
      A.framework.update(terminal ? Infinity : t.duration || 0, (s) => now - (A.arrivals.get(`${s.path}@${s.at}`) ?? -1e9), {complete: terminal, sig: SIG, selectedTool: A.selectedTool});
      const busy = A.framework.signals.some((s) => { const a = now - (A.arrivals.get(`${s.path}@${s.at}`) ?? -1e9); return a >= -1 && a <= SIG; });
      if (busy) A.liveRaf = requestAnimationFrame(frame); else A.liveRaf = null;
    };
    A.liveRaf = requestAnimationFrame(frame);
  }

  function fillLiveDrawer() {
    const host = $("#adv-drawer"); if (!host || !A.live?.timeline || A.live.timeline.available === false) return;
    fillEvidence(host, {method: A.live.method, timeline: A.live.timeline}, {title: "Latest evidence"});
  }

  // ---- images ----------------------------------------------------------------------------------
  async function attachImage(img, runId, artifact) {
    if (!runId || !artifact) return;
    const key = `${runId}/${artifact}`;
    try {
      let url = A.urls.get(key);
      if (!url) {
        const blob = await (await api(`/api/runs/${encodeURIComponent(runId)}/artifacts/${encodeURIComponent(artifact)}`)).blob();
        url = URL.createObjectURL(blob); A.urls.set(key, url);
      }
      if (img.isConnected || img.closest("#advisor-view")) img.src = url; else img.src = url;
      img.dataset.key = key;
    } catch { img.alt = `${img.alt} (unavailable)`; }
  }
  function revokeUnused(host) {
    const used = new Set([...host.querySelectorAll("img[data-key]")].map((i) => i.dataset.key));
    if (A.urls.size < 40) return;
    for (const [key, url] of A.urls) if (!used.has(key)) { URL.revokeObjectURL(url); A.urls.delete(key); }
  }

  function setup() {
    for (const b of document.querySelectorAll("#view-switch button")) b.addEventListener("click", () => {
      setView(b.dataset.view);
      if (b.dataset.view === "technical") window.scrollTo({top: 0});
    });
  }

  /** Timeline click: show that operation's run in the framework, highlight its worker and tool, show its evidence. */
  function selectTool(r, tool) {
    if (A.mode === "live") { A.selectedTool = tool.index; fillLiveDrawer(); return; }
    const index = A.data.runs.indexOf(r);
    if (index >= 0 && index !== A.focus) setFocus(index);
    A.selectedTool = tool.index;
    for (const rect of document.querySelectorAll("#advisor-view rect[data-tool]")) rect.classList.toggle("selected", rect.closest(".adv-tl")?.dataset.run === r.timeline.run_id && Number(rect.dataset.tool) === tool.index);
    updateAll(true);
  }

  window.StudioAdvisor = {setManifest, apply, setView, select, seekT, seekP, step, restart, startPlayback, stopPlayback, setTab, setFocus, state: A};
  setup();
})();
