"use strict";
/*
 * Advisor View execution framework: an event-driven, animated agent graph.
 *
 * Built once per recorded (or live) run from /api/demos/timelines data, then updated for a
 * replay position: `update(t, signalAge)` reconstructs every node's state from the event
 * prefix at recorded time t and draws the signals that are in flight. Nothing here is
 * decorative: each signal corresponds to one recorded event or scheduler record.
 *
 *   model_start / model_end        MODEL_REQUEST_STARTED / MODEL_RESPONSE_RECEIVED (activity model_request/response)
 *   message                        MESSAGE_SENT (assignment, verification request, report, peer message)
 *   plan_request                   TOOL_CALL_REQUESTED for Execute_Action_Plan
 *   physical dispatch / running    SCHEDULER_TASK_FINISHED records (enqueue, start and finish times)
 *   direct tool call (Raw)         TOOL_CALL_REQUESTED / TOOL_CALL_STARTED / TOOL_CALL_COMPLETED (no scheduler)
 *   observation                    TOOL_CALL_COMPLETED / TOOL_CALL_FAILED (public commit to the agent)
 *   private dependency ready       PLAN_DEPENDENCY_READY (scheduler-internal; never shown reaching the agent)
 *   planning                       PLAN_EVALUATION_COMPLETED (rollouts, backend, wall time)
 *   speculation                    SPECULATIVE_TASK_ADMITTED / SPECULATIVE_RESULT_ADOPTED / SPECULATIVE_TASK_CANCEL_REQUESTED
 *   memory                         EVIDENCE_OBSERVED, MEMORY_WRITTEN (working context), OPTIONAL_MEMORY_WRITTEN (notebook)
 *   coordinator                    COORDINATOR_PLAN_RECORDED / ESTIMATE_UPDATED / SYNTHESIS, FINAL_ANSWER_RECORDED
 */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const W = 1200, H = 470;
  const TOOL_SHORT = {OCR_Tool: "OCR", Visual_Grounding_Tool: "Grounding", Zoom_In_Tool: "Crop / zoom", Depth_Estimation_Tool: "Depth",
    Camera_Trajectory_Tool: "Camera trajectory", Python_Coding_Agent_Tool: "Python sandbox", Text_Search_Tool: "Text search",
    Webpage_Visit_Tool: "Webpage visit", Image_Search_Tool: "Image search"};
  const toolName = (t) => TOOL_SHORT[t] || String(t || "tool").replace(/_Tool$/, "").replaceAll("_", " ");
  const agentName = (a) => (/^worker_(\d+)$/.test(a || "") ? `Worker ${Number(a.split("_")[1])}` : a === "coordinator" ? "Coordinator" : a);
  const clip = (s, n) => { const v = String(s ?? ""); return v.length > n ? `${v.slice(0, n - 1)}…` : v; };
  const node = (tag, attrs = {}, text = null) => {
    const n = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    if (text !== null) n.textContent = text;
    return n;
  };

  class Framework {
    /**
     * @param host   container element
     * @param run    {method, timeline}
     * @param opts   {raw, scripted, modelLabel, onSelect(kind, id)}
     */
    constructor(host, run, opts) {
      this.host = host; this.run = run; this.t = run.timeline; this.opts = opts;
      this.paths = new Map(); this.boxes = new Map(); this.texts = new Map();
      this.prepare(); this.build();
    }

    // ---- data -----------------------------------------------------------------------------
    prepare() {
      const t = this.t;
      this.workers = (t.workers && t.workers.length) ? t.workers : ["worker_01"];
      const used = new Set((t.tools || []).map((x) => x.tool));
      for (const f of t.flow || []) if (f.type === "tool_request" && f.tool) used.add(f.tool);
      this.tools = [...used].filter(Boolean);
      this.raw = Boolean(this.opts.raw);
      this.planning = (t.planning || []).length > 0;
      this.speculation = (t.tools || []).some((x) => x.speculative) || (t.markers || []).some((m) => m.kind.startsWith("SPECULATIVE"));
      this.notebook = (t.flow || []).some((f) => f.type === "memory" && f.memory === "notebook");
      this.signals = this.deriveSignals();
    }

    deriveSignals() {
      const t = this.t; const s = [];
      const add = (at, path, cls, label, extra = {}) => { if (typeof at === "number" && Number.isFinite(at)) s.push({at, path, cls, label, ...extra}); };
      const wk = (a) => `w:${a}`;
      for (const f of t.flow || []) {
        const a = f.agent;
        if (f.type === "task") add(f.at, "in>coordinator", "request", "task");
        else if (f.type === "model_start" && this.isAgent(a)) add(f.at, `${this.key(a)}>model`, "model", "model request");
        else if (f.type === "model_end" && this.isAgent(a)) add(f.at, `model>${this.key(a)}`, "model", "model response");
        else if (f.type === "message" && this.isAgent(a) && this.isAgent(f.to)) {
          const label = {task_assignment: "assignment", verification_request: "verification request", candidate_answer: "report",
            hypothesis: "peer message", status_update: "status", final_result: "report"}[f.message] || f.message.replaceAll("_", " ");
          const cls = a === "coordinator" ? "control" : f.to === "coordinator" ? "report" : "peer";
          add(f.at, `${this.key(a)}>${this.key(f.to)}`, cls, label);
        } else if (f.type === "plan_request" && !this.raw) add(f.at, `${wk(a)}>sched`, "request", f.label || "action plan");
        else if (f.type === "observation" && f.tool && this.tools.includes(f.tool) && this.isAgent(a)) {
          add(f.at, `tool:${f.tool}>${wk(a)}`, f.ok === false ? "failure" : "evidence", clip(f.summary || "observation", 46), {agent: a, tool: f.tool});
        } else if (f.type === "final") add(f.at, "coordinator>out", "evidence", `final answer: ${clip(f.text, 24)}`);
      }
      for (const x of t.tools || []) {
        const enqueue = x.start - (x.queue_wait || 0);
        if (this.raw) add(x.start, `${wk(x.agent)}>tool:${x.tool}`, "request", clip(x.label, 34), {agent: x.agent, tool: x.tool});
        else {
          const planAction = Boolean(x.action);
          if (!planAction) add(enqueue, `${wk(x.agent)}>sched`, "request", clip(x.label, 34), {agent: x.agent});
          add(x.start, `sched>tool:${x.tool}`, x.speculative ? "speculative" : "request", planAction ? `dispatch ${clip(x.label, 28)}` : "dispatch", {tool: x.tool});
        }
      }
      for (const p of t.planning || []) {
        add(p.start, `${wk(p.agent)}>planning`, "planning", "evaluate plans");
        add(p.end, "planning>sched", "planning", `${(p.rollouts || 0).toLocaleString()} rollouts → strategy`);
      }
      const byAction = new Map((t.tools || []).filter((x) => x.action).map((x) => [x.action, x]));
      for (const m of t.markers || []) {
        const action = String(m.action || "").split(",")[0].trim();
        const tool = byAction.get(action)?.tool;
        if (m.kind === "PLAN_DEPENDENCY_READY" && tool && !this.raw) add(m.at, `tool:${tool}>sched`, "private", "private: input ready");
        else if (m.kind === "SPECULATIVE_TASK_ADMITTED") add(m.at, "spec>sched", "speculative", `admit alternative ${action}`);
        else if (m.kind === "SPECULATIVE_RESULT_ADOPTED") add(m.at, "spec>sched", "adopt", `adopt ★ ${action}`);
        else if (m.kind === "SPECULATIVE_TASK_CANCEL_REQUESTED") add(m.at, "spec>sched", "cancel", `cancel ✕ ${action}${m.backend_cancelled === false ? " (already running)" : ""}`);
      }
      return s.filter((x) => this.pathSpec(x.path)).sort((a, b) => a.at - b.at);
    }

    isAgent(a) { return a === "coordinator" || this.workers.includes(a); }
    key(a) { return a === "coordinator" ? "coordinator" : `w:${a}`; }
    /** Times at which something visible happens (for stepping and presentation pacing). */
    keyTimes() {
      const t = this.t; const times = this.signals.map((s) => s.at);
      for (const x of t.tools || []) times.push(x.start - (x.queue_wait || 0), x.start, x.end);
      for (const m of t.model || []) times.push(m.start, m.end);
      for (const p of t.planning || []) times.push(p.start, p.end);
      for (const f of t.flow || []) if (["agent_status", "coordinator", "memory", "decision"].includes(f.type)) times.push(f.at);
      return [...new Set(times.filter((x) => Number.isFinite(x)).map((x) => Math.round(x * 1e4) / 1e4))].sort((a, b) => a - b);
    }

    // ---- geometry -----------------------------------------------------------------------------
    layout() {
      const L = {input: {x: 20, y: 10, w: 190, h: 58}, coordinator: {x: 430, y: 6, w: 340, h: 78},
        out: {x: 990, y: 10, w: 190, h: 58}, model: {x: 990, y: 110, w: 190, h: 74}};
      const n = this.workers.length; const span = 760; const gap = 24;
      const ww = Math.min(470, (span - gap * (n - 1)) / n); const start = 200 + (span - (ww * n + gap * (n - 1))) / 2;
      this.workers.forEach((w, i) => { L[`w:${w}`] = {x: start + i * (ww + gap), y: 108, w: ww, h: 150}; });
      if (this.raw) L.bypass = {x: 160, y: 290, w: 820, h: 54};
      else { L.planning = {x: 160, y: 286, w: 220, h: 70}; L.sched = {x: 400, y: 286, w: 360, h: 70}; L.spec = {x: 780, y: 286, w: 200, h: 70}; }
      const m = this.tools.length || 1; const tw = Math.min(210, (1120 - 14 * (m - 1)) / m); const t0 = 40 + (1120 - (tw * m + 14 * (m - 1))) / 2;
      this.tools.forEach((tool, i) => { L[`tool:${tool}`] = {x: t0 + i * (tw + 14), y: 388, w: tw, h: 72}; });
      this.L = L;
    }

    pathSpec(key) {
      const L = this.L || (this.layout(), this.L);
      const [from, to] = key.split(">"); const a = L[from === "in" ? "input" : from]; const b = L[to];
      if (!a || !b) return null;
      const cx = (r) => r.x + r.w / 2;
      const workerIndex = (k) => this.workers.indexOf(k.slice(2));
      if (from === "in") return `M${a.x + a.w},${a.y + 34} C${a.x + a.w + 90},${a.y + 34} ${b.x - 90},${b.y + 40} ${b.x},${b.y + 40}`;
      if (to === "out") return `M${a.x + a.w},${a.y + 40} C${a.x + a.w + 90},${a.y + 40} ${b.x - 90},${b.y + 34} ${b.x},${b.y + 34}`;
      if (to === "model") {
        if (from === "coordinator") return `M${a.x + a.w},${a.y + 70} C${b.x + 40},${a.y + 70} ${b.x + 60},${b.y - 20} ${b.x + 70},${b.y}`;
        return `M${a.x + a.w - 30},${a.y} C${a.x + a.w - 10},${a.y - 26} ${b.x - 60},${b.y + 20} ${b.x},${b.y + 30}`;
      }
      if (from === "model") {
        if (to === "coordinator") return `M${a.x + 110},${a.y} C${a.x + 100},${a.y - 30} ${b.x + b.w + 50},${b.y + 86} ${b.x + b.w},${b.y + 86}`;
        return `M${a.x},${a.y + 56} C${a.x - 60},${a.y + 56} ${b.x + b.w + 10},${b.y - 30} ${b.x + b.w - 14},${b.y}`;
      }
      if (from === "coordinator" && to.startsWith("w:")) return `M${cx(a) - 20 + workerIndex(to) * 6},${a.y + a.h} C${cx(a) - 20},${a.y + a.h + 20} ${cx(b) - 24},${b.y - 22} ${cx(b) - 24},${b.y}`;
      if (from.startsWith("w:") && to === "coordinator") return `M${cx(a) + 24},${a.y} C${cx(a) + 24},${a.y - 22} ${cx(b) + 20},${b.y + b.h + 20} ${cx(b) + 20 + workerIndex(from) * 6},${b.y + b.h}`;
      if (from.startsWith("w:") && to.startsWith("w:")) {
        const right = a.x < b.x; const y = a.y + (right ? 58 : 78);
        return right ? `M${a.x + a.w},${y} L${b.x},${y}` : `M${a.x},${y} L${b.x + b.w},${y}`;
      }
      if (from.startsWith("w:") && to === "sched") return `M${cx(a) - 30},${a.y + a.h} C${cx(a) - 30},${a.y + a.h + 18} ${cx(b) - 60 + workerIndex(from) * 40},${b.y - 18} ${cx(b) - 60 + workerIndex(from) * 40},${b.y}`;
      if (from.startsWith("w:") && to === "planning") return `M${a.x + 30},${a.y + a.h} C${a.x + 30},${a.y + a.h + 18} ${cx(b)},${b.y - 18} ${cx(b)},${b.y}`;
      if (from === "planning" && to === "sched") return `M${a.x + a.w},${a.y + 37} L${b.x},${b.y + 37}`;
      if (from === "spec" && to === "sched") return `M${a.x},${a.y + 37} L${b.x + b.w},${b.y + 37}`;
      if (from === "sched" && to.startsWith("tool:")) return `M${cx(a)},${a.y + a.h} C${cx(a)},${a.y + a.h + 30} ${cx(b) - 14},${b.y - 30} ${cx(b) - 14},${b.y}`;
      if (from.startsWith("tool:") && to === "sched") return `M${cx(a) - 34},${a.y} C${cx(a) - 34},${a.y - 30} ${cx(b) - 30},${b.y + b.h + 30} ${cx(b) - 30},${b.y + b.h}`;
      if (from.startsWith("w:") && to.startsWith("tool:")) return `M${cx(a) - 30},${a.y + a.h} C${cx(a) - 30},${a.y + a.h + 80} ${cx(b) - 14},${b.y - 80} ${cx(b) - 14},${b.y}`;
      if (from.startsWith("tool:") && to.startsWith("w:")) {
        const lane = this.raw ? 0 : 1;
        return `M${cx(a) + 14},${a.y} C${cx(a) + 14},${a.y - 70 - lane * 20} ${cx(b) + 30},${b.y + b.h + 70 + lane * 20} ${cx(b) + 30},${b.y + b.h}`;
      }
      return null;
    }

    // ---- static build -------------------------------------------------------------------------
    build() {
      this.layout();
      const svg = node("svg", {viewBox: `0 0 ${W} ${H}`, class: "fw-svg", role: "img", "aria-label": "Animated agent execution framework"});
      const defs = node("defs");
      for (const cls of ["edge", "request", "model", "evidence", "control", "report", "peer", "planning", "speculative", "private", "adopt", "cancel", "failure"]) {
        const m = node("marker", {id: `fw-arrow-${cls}`, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse"});
        m.append(node("path", {d: "M0,0 L10,5 L0,10 z", class: `fw-head ${cls}`})); defs.append(m);
      }
      svg.append(defs);
      const edges = node("g", {class: "fw-edges"}); svg.append(edges);
      const keys = new Set(this.signals.map((s) => s.path));
      // Structural connections that exist in this run even before any signal travels on them.
      for (const w of this.workers) {
        keys.add(`coordinator>w:${w}`); keys.add(`w:${w}>coordinator`); keys.add(`w:${w}>model`); keys.add(`model>w:${w}`);
        for (const tool of this.tools) { if (this.raw) keys.add(`w:${w}>tool:${tool}`); keys.add(`tool:${tool}>w:${w}`); }
        if (!this.raw) keys.add(`w:${w}>sched`);
      }
      if (!this.raw) for (const tool of this.tools) keys.add(`sched>tool:${tool}`);
      keys.add("in>coordinator"); keys.add("coordinator>out"); keys.add("coordinator>model"); keys.add("model>coordinator");
      for (const key of keys) {
        const d = this.pathSpec(key); if (!d) continue;
        const cls = key.includes(">model") || key.startsWith("model>") ? "model" : key.startsWith("tool:") ? "evidence" : "edge";
        const p = node("path", {d, class: `fw-edge ${cls}`, "data-path": key, "marker-end": `url(#fw-arrow-${cls === "evidence" ? "evidence" : "edge"})`});
        edges.append(p); this.paths.set(key, p);
      }
      const boxes = node("g", {class: "fw-boxes"}); svg.append(boxes);
      const L = this.L;
      const box = (id, r, cls, title, lines = 1) => {
        const g = node("g", {class: `fw-box ${cls}`, "data-node": id, tabindex: 0, role: "button", "aria-label": title});
        g.append(node("rect", {x: r.x, y: r.y, width: r.w, height: r.h, rx: 12}));
        g.append(node("text", {x: r.x + 12, y: r.y + 22, class: "fw-title"}, clip(title, Math.floor((r.w - 20) / 8.6))));
        const texts = [];
        for (let i = 0; i < lines; i += 1) { const tx = node("text", {x: r.x + 12, y: r.y + 42 + i * 19, class: i === 0 ? "fw-state" : "fw-line"}); g.append(tx); texts.push(tx); }
        g.addEventListener("click", () => this.opts.onSelect?.(cls.split(" ")[0], id));
        boxes.append(g); this.boxes.set(id, g); this.texts.set(id, texts); return g;
      };
      box("input", L.input, "io", "Image + question", 1);
      box("coordinator", L.coordinator, "coordinator", "Coordinator · no tools", 2);
      box("out", L.out, "io out", "Final answer", 1);
      box("model", L.model, "modelsvc", this.opts.modelLabel || "Model", 2);
      for (const w of this.workers) {
        const r = L[`w:${w}`];
        box(`w:${w}`, r, "worker", agentName(w), 4);
        // Agent harness: model ↔ working memory → tool interface (+ optional notebook).
        const g = this.boxes.get(`w:${w}`); const hy = r.y + r.h - 31; const hw = (r.w - 24 - 16) / (this.notebook ? 4 : 3);
        const parts = [["model", "Model"], ["memory", "Working memory"], ["iface", "Tool interface"]].concat(this.notebook ? [["notebook", "Notebook"]] : []);
        parts.forEach(([k, text], i) => {
          const x = r.x + 12 + i * (hw + 5.3);
          const hg = node("g", {class: `fw-harness ${k}`, "data-harness": `${w}:${k}`});
          hg.append(node("rect", {x, y: hy, width: hw, height: 23, rx: 6}), node("text", {x: x + hw / 2, y: hy + 16, "text-anchor": "middle"}, text));
          g.append(hg);
        });
      }
      if (this.raw) {
        box("bypass", L.bypass, "exec bypass", "Direct tool calls — PARSEC-VL scheduling and planning bypassed (Raw)", 1);
      } else {
        box("planning", L.planning, `exec planning${this.planning ? "" : " unused"}`, "Monte Carlo planning", 2);
        box("sched", L.sched, "exec sched", `Scheduler · ${this.opts.schedulerLabel || "PARSEC-VL"}`, 2);
        box("spec", L.spec, `exec spec${this.speculation ? "" : " unused"}`, "Speculation", 2);
      }
      for (const tool of this.tools) box(`tool:${tool}`, L[`tool:${tool}`], "tool", toolName(tool), 2);
      svg.append(node("g", {class: "fw-signals"}));
      const legend = node("g", {class: "fw-legend", transform: `translate(20, ${H - 6})`});
      svg.append(legend);
      this.svg = svg;
      this.host.replaceChildren(svg);
    }

    // ---- per-position update ----------------------------------------------------------------
    /**
     * @param t     recorded time (seconds since the run's first event)
     * @param age   function(signal) → playback seconds since the signal fired (negative: not yet)
     * @param opts  {complete, sig, selectedTool, live}
     */
    update(t, age, opts = {}) {
      const tl = this.t; const done = Boolean(opts.complete);
      const within = (a, b) => t >= a && t < b;
      const flowUpTo = (tl.flow || []).filter((f) => f.at <= t + 1e-9);
      // Open work at t: a model request without its response, a started tool without its finished record.
      // Identical to the recorded intervals in replay, and correct for a live run still in progress.
      const ended = new Set(flowUpTo.filter((f) => f.type === "model_end").map((f) => f.request));
      const modelOpen = flowUpTo.filter((f) => f.type === "model_start" && !ended.has(f.request));
      const finished = (f) => (tl.tools || []).some((x) => ((f.task && x.task === f.task) || (f.invocation && x.invocation === f.invocation)) && x.end <= t + 1e-9);
      const known = (f) => (tl.tools || []).some((x) => (f.task && x.task === f.task) || (f.invocation && x.invocation === f.invocation));
      const liveRunning = flowUpTo.filter((f) => f.type === "tool_started" && !known(f) && !finished(f))
        .map((f) => ({agent: f.agent, tool: f.tool, label: toolName(f.tool), start: f.at, end: Infinity, queue_wait: 0, live: true}));
      const toolsAt = [...(tl.tools || []).filter((x) => within(x.start, x.end)), ...liveRunning];
      const last = (pred) => { for (let i = flowUpTo.length - 1; i >= 0; i -= 1) if (pred(flowUpTo[i])) return flowUpTo[i]; return null; };
      const set = (id, lines, cls) => {
        const g = this.boxes.get(id); if (!g) return;
        (this.texts.get(id) || []).forEach((tx, i) => { const v = lines[i] ?? ""; const short = clip(v, Math.max(18, Math.floor((Number(g.querySelector("rect").getAttribute("width")) - 22) / (i === 0 ? 7.4 : 6.6))));
          if (tx.textContent !== short) tx.textContent = short; tx.setAttribute("data-full", v); });
        for (const c of ["active", "waiting", "done", "pulse", "selected"]) g.classList.toggle(c, (cls || []).includes(c));
        let title = g.querySelector("title"); if (!title) { title = node("title"); g.prepend(title); }
        title.textContent = lines.filter(Boolean).join("\n");
      };
      // Model service
      const modelBusy = [...new Set(modelOpen.map((m) => agentName(m.agent)))];
      set("model", [modelBusy.length ? `PROCESSING: ${modelBusy.join(", ")}` : "idle", this.opts.scripted ? "scripted policy · no inference" : "Qwen3-VL-8B · shared"], modelBusy.length ? ["active"] : []);
      // Input / output
      set("input", [`${(tl.inputs || []).length || 1} image(s) · task sent at start`], flowUpTo.some((f) => f.type === "task") ? ["done"] : []);
      const final = last((f) => f.type === "final");
      set("out", [final ? `“${final.text}”` : "pending"], final ? ["done"] : []);
      // Coordinator
      const coordModel = modelOpen.some((m) => m.agent === "coordinator");
      const reports = flowUpTo.filter((f) => f.type === "message" && f.to === "coordinator").length;
      const assigned = flowUpTo.filter((f) => f.type === "message" && f.agent === "coordinator").length;
      const coordEvent = last((f) => (f.agent === "coordinator" && ["coordinator", "final", "message"].includes(f.type)) || (f.type === "message" && f.to === "coordinator"));
      let coordState = "receiving the task";
      if (coordEvent) {
        if (coordEvent.type === "final") coordState = `final answer “${coordEvent.text}”`;
        else if (coordEvent.type === "coordinator") coordState = coordEvent.text ? `${coordEvent.status}: ${coordEvent.text}` : coordEvent.status;
        else if (coordEvent.to === "coordinator") coordState = `received ${reports} worker report(s)`;
        else coordState = `assigned work (${assigned} message(s)) · waiting for reports`;
      }
      set("coordinator", [coordModel ? "MODEL PROCESSING" : coordState.toUpperCase().slice(0, 1) + coordState.slice(1),
        `${assigned} sent · ${reports} report(s) received`], coordModel ? ["active"] : final ? ["done"] : []);
      // Workers
      for (const w of this.workers) {
        const model = modelOpen.some((m) => m.agent === w);
        const running = toolsAt.filter((x) => x.agent === w);
        const queued = (tl.tools || []).filter((x) => x.agent === w && within(x.start - (x.queue_wait || 0), x.start) && x.queue_wait > 0.002);
        const planning = (tl.planning || []).some((p) => p.agent === w && within(p.start, Math.max(p.end, p.start + 0.002)));
        const mine = (f) => f.agent === w || (f.type === "message" && f.to === w);
        const ev = last(mine);
        let state = "waiting for assignment"; let cls = [];
        if (ev) {
          const words = (s) => String(s || "message").replaceAll("_", " ");
          const states = {message: () => (ev.to === w ? `received ${words(ev.message)}` : `sent ${words(ev.message)}`),
            model_start: () => "model processing", model_end: () => "model responded", decision: () => "action selected",
            plan_request: () => "action selected: plan", plan_declared: () => "plan declared", plan_selected: () => `plan strategy: ${ev.path || "selected"}`,
            tool_request: () => "action selected", tool_started: () => "executing tool", observation: () => "observation received", plan_result: () => "plan result received",
            memory: () => (ev.memory === "notebook" ? "writing notebook" : "updating working memory"),
            agent_status: () => (ev.status === "finished" ? "completed" : ev.status === "finding" ? "reporting finding" : ev.status)};
          state = (states[ev.type] || (() => ev.type))();
        }
        if (planning) { state = "evaluating plan"; cls = ["active"]; }
        if (queued.length) { state = "waiting for resource"; cls = ["waiting"]; }
        if (running.length) { state = `executing tool${running.length > 1 ? "s" : ""}`; cls = ["active"]; }
        if (model) { state = "model processing"; cls = ["active"]; }
        if (ev?.type === "agent_status" && ev.status === "finished" && !model && !running.length) cls = ["done"];
        if ((tl.tools || []).some((x) => x.agent === w && x.index === opts.selectedTool)) cls = [...cls, "selected"];
        const action = last((f) => f.agent === w && (f.type === "plan_request" || (f.type === "tool_request" && !f.plan_action)));
        const actionText = action ? action.label : (tl.tools || []).filter((x) => x.agent === w && x.start <= t).at(-1)?.label;
        const obs = last((f) => f.agent === w && (f.type === "observation" || (f.type === "agent_status" && f.status === "finding")));
        const finding = obs ? (obs.type === "observation" ? `${toolName(obs.tool)}: ${obs.summary || "returned"}` : `candidate answer ${obs.text}`) : "—";
        const active = [...running.map((x) => `${x.label} (running)`), ...queued.map((x) => `${x.label} (waiting)`)].join(" · ") || "—";
        set(`w:${w}`, [state.toUpperCase(), `Action: ${actionText || "—"}`, `Latest: ${finding}`, `Tools: ${active}`], cls);
        const g = this.boxes.get(`w:${w}`);
        const flash = (k, on) => g.querySelector(`[data-harness="${w}:${k}"]`)?.classList.toggle("on", Boolean(on));
        const recent = (pred) => (tl.flow || []).some((f) => f.agent === w && pred(f) && f.at <= t + 1e-9 && age({at: f.at, path: "", recentFlow: true}) >= 0 && age({at: f.at, path: "", recentFlow: true}) <= (opts.sig || 1));
        flash("model", model);
        flash("memory", recent((f) => f.type === "memory" && f.memory === "working"));
        flash("notebook", recent((f) => f.type === "memory" && f.memory === "notebook"));
        flash("iface", running.length || queued.length || recent((f) => f.type === "observation" || f.type === "tool_request" || f.type === "plan_request"));
      }
      // Execution layer
      if (!this.raw) {
        const runningAll = toolsAt;
        const queuedAll = (tl.tools || []).filter((x) => x.queue_wait > 0.002 && within(x.start - x.queue_wait, x.start));
        const multi = this.workers.length > 1;
        const tag = (x) => `${multi ? `${agentName(x.agent).replace("Worker ", "W")} ` : ""}${toolName(x.tool)}`;
        set("sched", [`running ${runningAll.length}${runningAll.length ? `: ${runningAll.map(tag).join(", ")}` : ""}`,
          queuedAll.length ? `waiting ${queuedAll.length}: ${queuedAll.map(tag).join(", ")}` : "queue empty"],
        queuedAll.length ? ["waiting"] : runningAll.length ? ["active"] : []);
        const plans = (tl.planning || []).filter((p) => p.start <= t);
        const planActive = (tl.planning || []).some((p) => within(p.start, Math.max(p.end, p.start + 0.002)));
        set("planning", this.planning ? [planActive ? "EVALUATING CANDIDATES" : plans.length ? `${plans.length} evaluation(s) done` : "waiting",
          plans.length ? `${plans.at(-1).candidates} candidates · ${(plans.at(-1).rollouts || 0).toLocaleString()} rollouts · ${plans.at(-1).backend}` : ""]
          : ["not used in this run", ""], planActive ? ["active"] : []);
        const marks = (tl.markers || []).filter((m) => m.at <= t + 1e-9 && m.kind.startsWith("SPECULATIVE"));
        const specRunning = runningAll.filter((x) => x.speculative);
        const lastMark = marks.at(-1);
        const adopted = marks.some((m) => m.kind === "SPECULATIVE_RESULT_ADOPTED"); const cancelled = marks.some((m) => m.kind === "SPECULATIVE_TASK_CANCEL_REQUESTED");
        const specState = [adopted ? "ADOPTED ★" : "", cancelled ? "cancel requested ✕" : "", specRunning.length ? "ALTERNATIVE RUNNING" : ""].filter(Boolean).join(" · ")
          || (lastMark ? "alternative admitted" : "waiting");
        set("spec", this.speculation ? [specState,
        `${marks.filter((m) => m.kind === "SPECULATIVE_TASK_ADMITTED").length} admitted · ${marks.filter((m) => m.kind === "SPECULATIVE_RESULT_ADOPTED").length} adopted`]
          : ["not used in this run", ""], specRunning.length ? ["active"] : lastMark?.kind === "SPECULATIVE_RESULT_ADOPTED" ? ["done"] : []);
      } else {
        const runningAll = toolsAt;
        set("bypass", [runningAll.length ? `${runningAll.map((x) => toolName(x.tool)).join(", ")} running — one call per model turn` : "one tool call per model turn"], runningAll.length ? ["active"] : []);
      }
      // Tools
      for (const tool of this.tools) {
        const calls = (tl.tools || []).filter((x) => x.tool === tool);
        const running = toolsAt.filter((x) => x.tool === tool); const waiting = calls.filter((x) => x.queue_wait > 0.002 && within(x.start - x.queue_wait, x.start));
        const finished = calls.filter((x) => x.end <= t);
        const multi = this.workers.length > 1;
        const who = (xs) => (multi ? ` (${xs.map((x) => agentName(x.agent).replace("Worker ", "W")).join(", ")})` : "");
        const lastObs = last((f) => f.type === "observation" && f.tool === tool);
        const selected = opts.selectedTool !== null && opts.selectedTool !== undefined && calls.some((x) => x.index === opts.selectedTool);
        set(`tool:${tool}`, [running.length ? `RUNNING ×${running.length}${who(running)}${running.some((x) => x.speculative) ? " (speculative)" : ""}${waiting.length ? ` · ${waiting.length} waiting${who(waiting)}` : ""}` : waiting.length ? `WAITING ×${waiting.length}${who(waiting)}` : finished.length ? `idle · ${finished.length} call(s) done` : "idle",
          lastObs ? clip(lastObs.summary || "returned", 60) : ""],
        [...(running.length ? ["active"] : waiting.length ? ["waiting"] : []), ...(selected ? ["selected"] : [])]);
      }
      // Signals in flight
      const layer = this.svg.querySelector(".fw-signals"); layer.replaceChildren();
      for (const p of this.paths.values()) p.classList.remove("hot");
      const sig = opts.sig || 1; let labels = 0;
      for (const s of this.signals) {
        const a = age(s); if (!(a >= 0 && a <= sig)) continue;
        const path = this.paths.get(s.path); if (!path) continue;
        path.classList.add("hot");
        const len = path.getTotalLength(); const pt = path.getPointAtLength(len * Math.min(1, a / sig * 1.0));
        const g = node("g", {class: `fw-signal ${s.cls}`, "data-signal": s.path, "data-at": s.at});
        g.append(node("circle", {cx: pt.x, cy: pt.y, r: 7}));
        if (labels < 8) {
          labels += 1;
          const text = node("text", {x: pt.x + 10, y: pt.y - 8, class: "fw-signal-label"}, s.label);
          g.append(text);
        }
        layer.append(g);
      }
    }
  }

  window.StudioAdvisorFlow = {Framework, toolName, agentName};
})();
