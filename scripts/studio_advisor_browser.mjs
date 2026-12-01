#!/usr/bin/env node
/*
 * Headless-Chrome verification of the Advisor View (advisor.js + advisor-flow.js).
 *
 *   STUDIO_VIEWER_TOKEN=... STUDIO_EVALUATOR_TOKEN=... node scripts/studio_advisor_browser.mjs \
 *     --base http://127.0.0.1:PORT --manifest outputs/parsec_vl/demos/manifest.json --out <dir> \
 *     [--live-fixture 1] [--real-live 1]
 *
 * Expectations come from the frozen manifest and from each run's events.jsonl (tool intervals are
 * recomputed here independently of the server), never from the UI itself. The animated framework
 * is tested dynamically: replay is stepped event by event and the signals, node states, evidence
 * and answers are asserted at each position. Live tests open the page first and then start the
 * live run from this script, with event-triggered assertions.
 * Screencast frames for GIFs are written to <out>/frames/<name>/ (assembled by the Python wrapper).
 */
import {spawn} from "node:child_process";
import {mkdirSync, mkdtempSync, readFileSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {dirname, join, resolve} from "node:path";

const args = Object.fromEntries(process.argv.slice(2).reduce((pairs, value, index, all) => {
  if (value.startsWith("--")) pairs.push([value.slice(2), all[index + 1]]);
  return pairs;
}, []));
const BASE = args.base; const OUT = args.out; const TOKEN = process.env.STUDIO_VIEWER_TOKEN; const EVALUATOR = process.env.STUDIO_EVALUATOR_TOKEN;
if (!BASE || !OUT || !args.manifest || !TOKEN || !EVALUATOR) { console.error("Need --base, --manifest, --out and both tokens"); process.exit(2); }
const ROOT = resolve(dirname(new URL(import.meta.url).pathname), "..");
const manifest = JSON.parse(readFileSync(args.manifest, "utf8"));
const runsDir = join(dirname(args.manifest), "runs");
for (const d of ["screenshots", "viewports", "frames"]) mkdirSync(join(OUT, d), {recursive: true});

// ---- Chrome ---------------------------------------------------------------------------------
const profile = mkdtempSync(join(tmpdir(), "studio-advisor-"));
const chrome = spawn(args.chrome || "google-chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "about:blank"], {stdio: ["ignore", "ignore", "pipe"]});
process.on("exit", () => { if (!chrome.killed) chrome.kill("SIGTERM"); });
const wsUrl = await new Promise((resolveUrl, reject) => {
  let buffer = "";
  chrome.stderr.on("data", (chunk) => { buffer += chunk; const m = /DevTools listening on (ws:\/\/\S+)/.exec(buffer); if (m) resolveUrl(m[1]); });
  setTimeout(() => reject(new Error("Chrome did not start")), 20000);
});
async function fetchRetry(url, options = {}, attempts = 5) {
  for (let i = 1; ; i += 1) { try { return await fetch(url, options); } catch (error) { if (i >= attempts) throw error; await new Promise((r) => setTimeout(r, 300 * i)); } }
}
const page = (await (await fetchRetry(`http://127.0.0.1:${new URL(wsUrl).port}/json/list`)).json()).find((t) => t.type === "page");
const socket = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => socket.addEventListener("open", r, {once: true}));
let nextId = 0; const pending = new Map(); let problems = []; let frameSink = null;
socket.addEventListener("message", (message) => {
  const data = JSON.parse(message.data);
  if (data.id && pending.has(data.id)) { const {resolve: ok, reject} = pending.get(data.id); pending.delete(data.id); if (data.error) reject(new Error(data.error.message)); else ok(data.result); }
  else if (data.method === "Page.screencastFrame") {
    if (frameSink) frameSink(data.params);
    socket.send(JSON.stringify({id: ++nextId, method: "Page.screencastFrameAck", params: {sessionId: data.params.sessionId}}));
  }
  else if (data.method === "Runtime.exceptionThrown") problems.push(`exception: ${data.params.exceptionDetails.exception?.description || data.params.exceptionDetails.text}`);
  else if (data.method === "Runtime.consoleAPICalled" && data.params.type === "error") problems.push(`console.error: ${data.params.args.map((a) => a.value ?? a.description).join(" ")}`);
  else if (data.method === "Log.entryAdded" && data.params.entry.level === "error" && !/favicon/.test(data.params.entry.url || "")) problems.push(`log: ${data.params.entry.text} ${data.params.entry.url || ""}`);
});
const send = (method, params = {}) => new Promise((ok, reject) => { const id = ++nextId; pending.set(id, {resolve: ok, reject}); socket.send(JSON.stringify({id, method, params})); });
const evaluate = async (expression) => {
  const result = await send("Runtime.evaluate", {expression, awaitPromise: true, returnByValue: true});
  if (result.exceptionDetails) throw new Error(`${expression.slice(0, 80)}: ${result.exceptionDetails.exception?.description}`);
  return result.result.value;
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitFor(expression, timeout = 15000) { const end = Date.now() + timeout; while (Date.now() < end) { if (await evaluate(expression).catch(() => false)) return true; await sleep(120); } return false; }
const viewport = (width, height) => send("Emulation.setDeviceMetricsOverride", {width, height, deviceScaleFactor: 1, mobile: false});
await send("Page.enable"); await send("Runtime.enable"); await send("Log.enable");
await viewport(1600, 900);

const checks = []; const screenshots = []; const recordings = [];
function check(name, ok, detail = "") { checks.push({name, ok: Boolean(ok), detail}); if (!ok) console.log(`FAIL ${name}${detail ? ` — ${String(detail).slice(0, 300)}` : ""}`); return Boolean(ok); }
async function ticket(evaluator) {
  const headers = {"X-Studio-Token": TOKEN, "Content-Type": "application/json"};
  if (evaluator) headers["X-Studio-Evaluator-Token"] = EVALUATOR;
  const response = await fetchRetry(`${BASE}/api/launch-tickets`, {method: "POST", headers, body: JSON.stringify({ttl_seconds: 120, ...(evaluator ? {scopes: ["evaluator"]} : {})})});
  return (await response.json()).ticket;
}
let loads = 0;
async function open(fragment = {}, {evaluator = true, theme = "light"} = {}) {
  await send("Page.navigate", {url: `${BASE}/health?blank=${loads}`}); await sleep(300);
  problems = [];
  await evaluate(`localStorage.setItem("studio.theme", ${JSON.stringify(theme)}); localStorage.setItem("studio.flowAnimation", "off"); true`);
  loads += 1;
  await send("Page.navigate", {url: `${BASE}/?view=${loads}#${new URLSearchParams({ticket: await ticket(evaluator), ...fragment})}`});
  await waitFor(`typeof state !== "undefined" && state.connected && window.StudioAdvisor?.state.manifest`, 20000);
}
const ready = (n) => waitFor(`document.querySelectorAll("#adv-timelines .adv-tl").length === ${n} && window.StudioAdvisor.state.data?.runs.length === ${n}
  && window.StudioAdvisor.state.framework && document.querySelector("#adv-flow-host .fw-svg")`, 20000);
async function shot(name, {dir = "screenshots", label = "REAL", full = false} = {}) {
  await evaluate("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 250))))");
  const result = await send("Page.captureScreenshot", {format: "png", captureBeyondViewport: full});
  const bytes = Buffer.from(result.data, "base64"); const file = join(dir, `${name}.png`);
  writeFileSync(join(OUT, file), bytes);
  check(`screenshot ${name}`, bytes.readUInt32BE(0) === 0x89504e47 && bytes.length > 6000, `${bytes.length} bytes`);
  if (dir === "screenshots") screenshots.push({name, file, label});
}
const scrollTo = (selector) => evaluate(`(() => { const n = document.querySelector(${JSON.stringify(selector)}); if (!n) return false; window.scrollTo(0, n.getBoundingClientRect().top + scrollY - 8); return true; })()`);

// ---- expectations from the recorded files ----------------------------------------------------
const demo = (id) => manifest.demos.find((d) => d.id === id);
function representative(recorded) {
  const runs = recorded.runs.filter((r) => typeof r.answer_ready_seconds === "number");
  const sorted = [...runs].sort((a, b) => a.answer_ready_seconds - b.answer_ready_seconds);
  return sorted[Math.floor((sorted.length - 1) / 2)] || recorded.runs[0];
}
function recorded(runId) {
  const events = readFileSync(join(runsDir, runId, "events.jsonl"), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
  const origin = Date.parse(events[0].timestamp) / 1000;
  const stamp = (v) => Date.parse(v) / 1000 - origin;
  let tools = events.filter((e) => e.event_type === "SCHEDULER_TASK_FINISHED" && e.payload?.operation !== "Execute_Action_Plan" && e.payload?.start_wall)
    .map((e) => { const s = stamp(e.payload.start_wall); return {tool: e.payload.operation, agent: e.payload.agent_id, start: s, end: s + e.payload.finish_time - e.payload.start_time,
      queue: e.payload.enqueue_time !== undefined && e.payload.enqueue_time !== null ? e.payload.start_time - e.payload.enqueue_time : 0}; });
  if (!tools.length) {
    const started = new Map();
    for (const e of events) {
      const key = e.payload?.invocation_id;
      if (e.event_type === "TOOL_CALL_STARTED" && key && e.tool_name !== "Execute_Action_Plan") started.set(key, [stamp(e.timestamp), e.tool_name, e.agent_id]);
      else if (["TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED"].includes(e.event_type) && started.has(key)) { const [s, tool, agent] = started.get(key); tools.push({tool, agent, start: s, end: stamp(e.timestamp), queue: 0}); }
    }
  }
  const answer = events.find((e) => e.event_type === "FINAL_ANSWER_RECORDED");
  const at = (type) => events.filter((e) => e.event_type === type).map((e) => ({at: stamp(e.timestamp), e}));
  return {tools: tools.sort((a, b) => a.start - b.start), answer: answer ? stamp(answer.timestamp) : null, events, at};
}
const fmtMs = (s) => (s < 1 ? `${Math.round(s * 1000)} ms` : s < 10 ? `${s.toFixed(2)} s` : `${s.toFixed(1)} s`);
const answerText = (v) => (v === null || v === undefined ? "—" : typeof v === "object" ? JSON.stringify(v) : String(v));
const view = () => evaluate(`(() => {
  const A = window.StudioAdvisor.state;
  return {advisorMode: document.body.classList.contains("advisor-mode"), item: A.item?.key, kind: A.kind, methods: A.methods, focus: A.focus, tab: A.tab,
    runs: (A.data?.runs || []).map((r) => r.timeline.run_id), driving: A.framework?.t?.run_id,
    headline: [...document.querySelectorAll(".adv-stat")].map((n) => n.textContent),
    answers: [...document.querySelectorAll(".adv-answer-row")].map((n) => ({value: n.querySelector(".adv-answer-value").textContent, eval: n.querySelector(".adv-eval")?.textContent || ""})),
    scales: [...document.querySelectorAll("#adv-timelines .adv-svg")].map((s) => s.dataset.scale),
    findings: document.querySelectorAll("#adv-findings .adv-steps li").length, why: document.querySelector(".adv-why")?.textContent || ""};
})()`);
const snap = () => evaluate(`(() => { const A = window.StudioAdvisor.state; const f = A.framework;
  return {run: f?.t?.run_id, t: A.t, p: A.p, playing: A.playing,
    nodes: Object.fromEntries([...document.querySelectorAll("#adv-flow-host .fw-box")].map((g) => [g.dataset.node,
      {cls: [...g.classList].filter((c) => ["active", "waiting", "done", "selected", "unused"].includes(c)), text: [...g.querySelectorAll("text")].map((x) => x.textContent).join(" | ")}])),
    signals: [...document.querySelectorAll("#adv-flow-host .fw-signal")].map((s) => ({path: s.dataset.signal, cls: [...s.classList].find((c) => c !== "fw-signal"), at: Number(s.dataset.at)})),
    now: document.querySelector("#adv-now")?.textContent || "", drawer: document.querySelector("#adv-drawer")?.textContent || "",
    answers: [...document.querySelectorAll(".adv-answer-row")].map((n) => n.textContent)}; })()`);
/** Seek so that the first signal matching (path regex, class) is halfway along its connection. */
const seekSignal = (pathRe, cls, nth = 0) => evaluate(`(() => { const A = window.StudioAdvisor.state; const re = new RegExp(${JSON.stringify(pathRe)});
  const s = A.framework.signals.filter((x) => re.test(x.path) && (!${JSON.stringify(cls)} || x.cls === ${JSON.stringify(cls)}))[${nth}];
  if (!s) return null; window.StudioAdvisor.stopPlayback(); window.StudioAdvisor.seekT(s.at); window.StudioAdvisor.seekP(A.p + 0.45); return s.at; })()`);
async function stepAll(max = 400) {
  await evaluate(`window.StudioAdvisor.stopPlayback(); window.StudioAdvisor.restart(); true`);
  const seen = [await snap()];
  for (let i = 0; i < max; i += 1) {
    await evaluate(`window.StudioAdvisor.step(1); true`);
    const s = await snap(); seen.push(s);
    if (await evaluate(`window.StudioAdvisor.state.t >= window.StudioAdvisor.state.clock.end - 1e-9`)) break;
  }
  return seen;
}

// Comparison checks (Performance comparison tab content; the DOM is present in both tabs).
async function verifyComparison(tag, demoId, kind, methods) {
  const comparison = demo(demoId).comparisons[kind];
  const v = await view();
  check(`${tag}: methodologies ${methods.join(", ")}`, JSON.stringify(v.methods) === JSON.stringify(methods), JSON.stringify(v.methods));
  const expected = methods.map((m) => representative(comparison.recorded[m]));
  check(`${tag}: replayed runs are the median recorded trials`, JSON.stringify(v.runs) === JSON.stringify(expected.map((r) => r.run_id)), JSON.stringify(v.runs));
  check(`${tag}: one shared time scale`, new Set(v.scales).size === 1 && v.scales.length === methods.length, JSON.stringify(v.scales));
  methods.forEach((m, i) => {
    const rec = comparison.recorded[m];
    check(`${tag} ${m}: headline mean ${fmtMs(rec.answer_ready_mean)}`, v.headline[i]?.includes(fmtMs(rec.answer_ready_mean)), v.headline[i]);
    if (rec.trials > 1) check(`${tag} ${m}: labelled as a mean of ${rec.trials} trials`, v.headline[i]?.includes(`mean of ${rec.trials} trials`), v.headline[i]);
    check(`${tag} ${m}: final answer ${answerText(expected[i].final_answer)}`, v.answers[i]?.value === answerText(expected[i].final_answer), JSON.stringify(v.answers[i]));
    const correct = expected[i].evaluation?.correct;
    if (typeof correct === "boolean") check(`${tag} ${m}: evaluation ${correct ? "Correct" : "Incorrect"} for the evaluator`, v.answers[i]?.eval === (correct ? "Correct" : "Incorrect"), JSON.stringify(v.answers[i]));
  });
  if (comparison.comparison_type === "fixed_workload" && methods.length > 1) {
    const ratio = comparison.recorded[methods[0]].answer_ready_mean / comparison.recorded[methods[1]].answer_ready_mean;
    const text = ratio >= 1 ? `${ratio.toFixed(2)}× faster` : `${(1 / ratio).toFixed(2)}× slower`;
    check(`${tag}: speed-up from trial means (${text})`, v.headline[1]?.includes(text), v.headline[1]);
  } else if (methods.length > 1) {
    check(`${tag}: adaptive comparison claims no scheduler speed-up`, v.headline.slice(1).every((h) => h.includes("not a scheduler speed-up") && !/faster than/.test(h)), JSON.stringify(v.headline));
  }
  for (const [i, run] of expected.entries()) {
    const rec = recorded(run.run_id);
    const drawn = await evaluate(`[...document.querySelectorAll("#adv-timelines .adv-tl")[${i}].querySelectorAll("rect.adv-bar[data-tool]")].map((r) => [Number(r.dataset.start), Number(r.dataset.end)]).sort((a, b) => a[0] - b[0])`);
    check(`${tag} ${methods[i]}: ${rec.tools.length} tool intervals match the recorded events`,
      drawn.length === rec.tools.length && drawn.every(([s, e], k) => Math.abs(s - rec.tools[k].start) < 0.002 && Math.abs(e - rec.tools[k].end) < 0.002), `${JSON.stringify(drawn.slice(0, 2))} vs ${JSON.stringify(rec.tools.slice(0, 2))}`);
    const answerAt = await evaluate(`Number(document.querySelectorAll("#adv-timelines .adv-tl")[${i}].querySelector(".adv-answer")?.dataset.start)`);
    check(`${tag} ${methods[i]}: answer marker at the recorded final-answer time`, rec.answer !== null && Math.abs(answerAt - rec.answer) < 0.002, `${answerAt} vs ${rec.answer}`);
  }
  return expected;
}

/** Event-sequence checks on the animated framework for the driving run. */
async function verifyAnimation(tag, runId, {multiStep = false, workers = 1, raw = false} = {}) {
  const rec = recorded(runId);
  const s = await snap();
  check(`${tag}: framework drives ${runId}`, s.run === runId, s.run);
  check(`${tag}: framework shows ${workers} worker(s), coordinator, model interface and tools`, Object.keys(s.nodes).filter((k) => k.startsWith("w:")).length === workers
    && s.nodes.coordinator && s.nodes.model && Object.keys(s.nodes).some((k) => k.startsWith("tool:")), Object.keys(s.nodes).join(","));
  check(`${tag}: ${raw ? "Raw shows the scheduler bypassed" : "scheduler shown in the execution layer"}`, raw ? Boolean(s.nodes.bypass) && !s.nodes.sched : Boolean(s.nodes.sched) && !s.nodes.bypass);
  const seen = await stepAll();
  const first = seen[0];
  check(`${tag}: at the start no answer, no evidence and no evaluation are visible`, first.answers.every((a) => a.includes("—") && !/Correct|Incorrect/.test(a)) && /No tool result has returned yet/.test(first.drawer), first.drawer.slice(0, 120));
  const sig = seen.flatMap((x) => x.signals.map((y) => ({...y, t: x.t})));
  const has = (re, cls) => sig.some((x) => re.test(x.path) && (!cls || x.cls === cls));
  check(`${tag}: assignment travels coordinator → worker`, has(/^coordinator>w:/, "control"));
  check(`${tag}: model request travels worker → model interface and back`, has(/^w:.*>model$/, "model") && has(/^model>w:/, "model"));
  check(`${tag}: tool request travels toward the tool`, raw ? has(/^w:.*>tool:/, "request") : has(/^sched>tool:/));
  check(`${tag}: observation travels tool → worker`, has(/^tool:.*>w:/, "evidence"));
  check(`${tag}: report travels worker → coordinator`, has(/^w:.*>coordinator$/, "report"));
  check(`${tag}: final answer travels coordinator → output`, has(/^coordinator>out$/));
  check(`${tag}: a tool node is shown running during its recorded interval`, seen.some((x) => Object.entries(x.nodes).some(([k, n]) => k.startsWith("tool:") && n.cls.includes("active") && /RUNNING/.test(n.text))));
  // Every observation signal fires exactly at a recorded TOOL_CALL_COMPLETED / FAILED of the same tool and agent.
  const commits = rec.events.filter((e) => ["TOOL_CALL_COMPLETED", "TOOL_CALL_FAILED"].includes(e.event_type) && e.tool_name !== "Execute_Action_Plan")
    .map((e) => ({at: Date.parse(e.timestamp) / 1000 - Date.parse(rec.events[0].timestamp) / 1000, tool: e.tool_name, agent: e.agent_id}));
  const obs = [...new Map(sig.filter((x) => /^tool:.*>w:/.test(x.path)).map((x) => [`${x.path}@${x.at}`, x])).values()];
  check(`${tag}: every observation signal matches a recorded commit (tool, agent, time)`, obs.length > 0 && obs.every((o) => commits.some((c) => Math.abs(c.at - o.at) < 0.002
    && o.path === `tool:${c.tool}>w:${c.agent}`)), JSON.stringify(obs.slice(0, 2)));
  // Model processing state is shown during recorded model requests.
  check(`${tag}: worker shows MODEL PROCESSING during a recorded model request`, seen.some((x) => Object.entries(x.nodes).some(([k, n]) => k.startsWith("w:") && /MODEL PROCESSING/.test(n.text))));
  if (multiStep) {
    // Iterative loop: model → tool → observation → next model request, more than once.
    let loops = 0; let phase = 0;
    for (const x of sig.sort((a, b) => a.at - b.at)) {
      if (phase === 0 && /^w:.*>model$/.test(x.path)) phase = 1;
      else if (phase === 1 && (/^w:.*>tool:/.test(x.path) || /^sched>tool:/.test(x.path))) phase = 2;
      else if (phase === 2 && /^tool:.*>w:/.test(x.path)) phase = 3;
      else if (phase === 3 && /^w:.*>model$/.test(x.path)) { loops += 1; phase = 1; }
    }
    check(`${tag}: iterative loop model → tool → observation → next model request repeats (${loops}×)`, loops >= 3, String(loops));
    check(`${tag}: “ACTION SELECTED” and “OBSERVATION RECEIVED” narrated from recorded events`, seen.some((x) => /ACTION SELECTED/.test(x.now)) && seen.some((x) => /OBSERVATION RECEIVED/.test(x.now)));
  }
  const last = seen.at(-1);
  check(`${tag}: at the end the final answer and evaluation appear`, last.answers.length > 0 && last.answers.every((a) => !a.includes("not yet answered")) && /Correct|Incorrect/.test(last.answers.join(" ")), JSON.stringify(last.answers));
  return {seen, rec};
}

// --live-compare-only runs just section G (the recorded-replay suite is skipped).
const ONLY_LIVE_COMPARE = Boolean(args["live-compare-only"]);
if (!ONLY_LIVE_COMPARE) {
// ---- A. default: Advisor View, Execution flow -----------------------------------------------
await open();
check("Advisor View is the default presentation mode", await waitFor(`document.body.classList.contains("advisor-mode") && !document.querySelector("#advisor-view").classList.contains("hidden")`));
check("default example: dependency-aware execution, Sequential vs Further E5", await ready(2));
check("Execution flow is the default tab", (await evaluate(`window.StudioAdvisor.state.tab`)) === "flow" && await evaluate(`!document.querySelector("#adv-pane-flow").classList.contains("hidden")`));
const d1 = demo(1).comparisons.fixed;
await verifyComparison("dependency [fixed]", 1, "fixed", ["sequential", "e5-further"]);
const e5 = representative(d1.recorded["e5-further"]); const seq = representative(d1.recorded.sequential);
check("framework replay defaults to Further E5 (the primary recording)", (await view()).driving === e5.run_id);
const layout = await evaluate(`(() => { const f = document.querySelector("#adv-flow-host .fw-svg").getBoundingClientRect(); return {top: f.top, bottom: f.bottom, width: f.width, inner: innerHeight,
  overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth}; })()`);
check("1600×900: animated framework starts in the first screen and is large", layout.top < 520 && layout.width > 1000 && layout.overflow <= 1, JSON.stringify(layout));
const anim1 = await verifyAnimation("dependency E5 further", e5.run_id);
// Concurrency: OCR and grounding both active in the framework at the same moment.
const r1 = recorded(e5.run_id); const g = r1.tools.find((x) => x.tool === "Visual_Grounding_Tool"); const o = r1.tools.find((x) => x.tool === "OCR_Tool");
const overlapAt = (Math.max(g.start, o.start) + Math.min(g.end, o.end)) / 2;
await evaluate(`window.StudioAdvisor.seekT(${overlapAt}); true`);
let s = await snap();
check("Further E5: grounding and full-image OCR shown executing simultaneously", s.nodes["tool:Visual_Grounding_Tool"]?.cls.includes("active") && s.nodes["tool:OCR_Tool"]?.cls.includes("active")
  && /running 2/.test(s.nodes.sched.text), JSON.stringify([s.nodes["tool:Visual_Grounding_Tool"], s.nodes["tool:OCR_Tool"], s.nodes.sched.text]));
await shot("04-two-tools-executing-concurrently", {label: "CONTROLLED PLAN + REAL TOOLS"});
// Private dependency-ready signal: grounding → scheduler, before grounding's public observation reaches the worker.
const privateAt = await seekSignal("^tool:Visual_Grounding_Tool>sched$", "private");
s = await snap();
const groundingCommit = r1.events.find((e) => e.event_type === "TOOL_CALL_COMPLETED" && e.tool_name === "Visual_Grounding_Tool");
const commitAt = Date.parse(groundingCommit.timestamp) / 1000 - Date.parse(r1.events[0].timestamp) / 1000;
check("Further E5: private dependency-ready signal goes to the scheduler, not to the worker", privateAt !== null && s.signals.some((x) => x.cls === "private")
  && !s.signals.some((x) => x.path === "tool:Visual_Grounding_Tool>w:worker_01"), JSON.stringify(s.signals));
check("Further E5: the dependency became ready before grounding's public observation was committed", privateAt < commitAt, `${privateAt} vs ${commitAt}`);
const cropStart = r1.tools.find((x) => x.tool === "Zoom_In_Tool").start;
check("Further E5: the crop started before grounding's public commit (early dispatch)", cropStart < commitAt, `${cropStart} vs ${commitAt}`);
// Sequential E0 drives the framework: grounding waits while OCR runs.
await evaluate(`window.StudioAdvisor.setFocus(0); true`);
const r0 = recorded(seq.run_id); const gq = r0.tools.find((x) => x.tool === "Visual_Grounding_Tool");
check("Sequential E0 recording waits in the scheduler queue", gq.queue > 0.05, String(gq.queue));
await evaluate(`window.StudioAdvisor.seekT(${gq.start - gq.queue / 2}); true`);
s = await snap();
check("Framework replay switch: Sequential E0 now drives the framework", s.run === seq.run_id, s.run);
check("Sequential E0: OCR running while grounding waits (scheduler admits one at a time)", s.nodes["tool:OCR_Tool"]?.cls.includes("active") && s.nodes["tool:Visual_Grounding_Tool"]?.cls.includes("waiting")
  && /waiting 1/.test(s.nodes.sched.text), JSON.stringify([s.nodes["tool:OCR_Tool"], s.nodes["tool:Visual_Grounding_Tool"], s.nodes.sched.text]));
const reqAt = await seekSignal("^sched>tool:OCR_Tool$", "request");
await shot("03-animated-tool-request", {label: "CONTROLLED PLAN + REAL TOOLS"});
check("tool request signal is animated toward the tool", reqAt !== null && (await snap()).signals.some((x) => x.path === "sched>tool:OCR_Tool"));
const obsAt = await seekSignal("^tool:.*>w:worker_01$", "evidence");
s = await snap();
check("observation signal returns to the worker with the recorded result", obsAt !== null && s.signals.some((x) => /^tool:.*>w:worker_01$/.test(x.path) && x.cls === "evidence"));
check("evidence drawer shows the observation that just returned", /read “EXIT 42”|located 1 region|cropped region/.test(s.drawer), s.drawer.slice(0, 200));
await shot("05-tool-observation-returning", {label: "CONTROLLED PLAN + REAL TOOLS"});
check("no console errors (dependency demonstration)", problems.length === 0, problems.join(" | "));

// ---- B. replay controls -------------------------------------------------------------------------
await open({demo: "1", kind: "fixed"}); await ready(2);
await evaluate(`window.StudioAdvisor.restart(); true`);
const p0 = await evaluate(`window.StudioAdvisor.state.p`);
await evaluate(`document.querySelector("#adv-play").click(); true`);
await sleep(1200);
const playing = await evaluate(`({p: window.StudioAdvisor.state.p, playing: window.StudioAdvisor.state.playing, label: document.querySelector("#adv-play").textContent})`);
check("Play advances the shared replay clock", playing.playing && playing.p > p0 + 0.5 && /Pause/.test(playing.label), JSON.stringify(playing));
await evaluate(`document.querySelector("#adv-play").click(); true`);
const paused = await evaluate(`window.StudioAdvisor.state.p`); await sleep(500);
check("Pause stops the clock", Math.abs((await evaluate(`window.StudioAdvisor.state.p`)) - paused) < 1e-6 && !(await evaluate(`window.StudioAdvisor.state.playing`)));
await evaluate(`document.querySelector("#adv-speed").value = "4"; document.querySelector("#adv-speed").dispatchEvent(new Event("change")); window.StudioAdvisor.restart(); document.querySelector("#adv-play").click(); true`);
await sleep(800); const fast = await evaluate(`window.StudioAdvisor.state.p`);
await evaluate(`window.StudioAdvisor.stopPlayback(); document.querySelector("#adv-speed").value = "1"; document.querySelector("#adv-speed").dispatchEvent(new Event("change")); window.StudioAdvisor.restart(); document.querySelector("#adv-play").click(); true`);
await sleep(800); const normal = await evaluate(`window.StudioAdvisor.state.p`);
await evaluate(`window.StudioAdvisor.stopPlayback(); true`);
check("Playback speed 4× advances about four times faster than 1×", fast > normal * 2.5, `${fast} vs ${normal}`);
await evaluate(`document.querySelector("#adv-restart").click(); true`);
s = await snap();
check("Restart returns to the beginning with answers sealed", s.p === 0 && s.answers.every((a) => a.includes("—")), JSON.stringify(s.answers));
const tA = await evaluate(`window.StudioAdvisor.step(1); window.StudioAdvisor.step(1); window.StudioAdvisor.step(1); window.StudioAdvisor.state.t`);
const tB = await evaluate(`window.StudioAdvisor.step(1); window.StudioAdvisor.state.t`);
const tC = await evaluate(`window.StudioAdvisor.step(-1); window.StudioAdvisor.state.t`);
check("Next and previous step move between recorded events", tB > tA && tC < tB, `${tA} ${tB} ${tC}`);
await evaluate(`document.querySelector("#adv-next").click(); document.querySelector("#adv-prev").click(); true`);
// Seeking reconstructs the same state from the visible prefix, whichever direction it comes from.
const target = overlapAt;
await evaluate(`window.StudioAdvisor.setFocus(1); window.StudioAdvisor.seekT(0); window.StudioAdvisor.seekT(${target}); true`);
const forward = await snap();
await evaluate(`window.StudioAdvisor.seekT(window.StudioAdvisor.state.clock.end); window.StudioAdvisor.seekT(${target}); true`);
const backward = await snap();
check("seeking forward and backward reconstruct identical framework state", JSON.stringify(forward.nodes) === JSON.stringify(backward.nodes) && JSON.stringify(forward.signals) === JSON.stringify(backward.signals));
const cursor = await evaluate(`(() => { const svg = document.querySelector("#adv-timelines .adv-svg"); const c = svg.querySelector(".adv-cursor"); const x0 = Number(c.dataset.x0), w = Number(c.dataset.w);
  return {x: Number(c.getAttribute("x1")), expect: x0 + Math.min(1, window.StudioAdvisor.state.t / Number(svg.dataset.scale)) * w}; })()`);
check("timeline cursor matches the shared replay position", Math.abs(cursor.x - cursor.expect) < 0.5, JSON.stringify(cursor));
const sync = await evaluate(`(() => { const A = window.StudioAdvisor.state; const times = [...document.querySelectorAll("#adv-findings .adv-steps li[data-at]")].map((li) => Number(li.dataset.at));
  return {t: A.t, maxFinding: Math.max(0, ...times), driving: A.framework.t.run_id, findingsRun: document.querySelector("#adv-findings .adv-sub").textContent}; })()`);
check("findings show only steps up to the replay position, for the driving run", sync.maxFinding <= sync.t + 1e-6 && sync.findingsRun.startsWith("Further PARSEC-VL"), JSON.stringify(sync));
await evaluate(`document.querySelector("#adv-pacing").value = "recorded"; document.querySelector("#adv-pacing").dispatchEvent(new Event("change")); true`);
const linear = await evaluate(`({pend: window.StudioAdvisor.state.clock.pend, end: window.StudioAdvisor.state.clock.end, label: document.querySelector("#adv-clock").textContent})`);
check("Recorded-time pacing plays at recorded speed and is labelled", Math.abs(linear.pend - linear.end) < 1e-6 && !/presentation pacing/.test(linear.label), JSON.stringify(linear));
await evaluate(`document.querySelector("#adv-pacing").value = "presentation"; document.querySelector("#adv-pacing").dispatchEvent(new Event("change")); true`);
check("Presentation pacing is labelled as differing from recorded time", /playback time ≠ recorded time/.test(await evaluate(`document.querySelector("#adv-clock").textContent`)) || await evaluate(`window.StudioAdvisor.state.t >= window.StudioAdvisor.state.clock.end`));
// Clicking a timeline operation highlights its worker and tool and shows its evidence.
await evaluate(`(() => { const r = [...document.querySelectorAll("#adv-timelines .adv-tl")[1].querySelectorAll("rect.adv-bar[data-tool]")].find((x) => /Crop/.test(x.textContent)); r.dispatchEvent(new MouseEvent("click", {bubbles: true})); return true; })()`);
await evaluate(`window.StudioAdvisor.seekT(window.StudioAdvisor.state.clock.end); true`);
s = await snap();
check("timeline click highlights the tool and its worker in the framework", s.nodes["tool:Zoom_In_Tool"]?.cls.includes("selected") && s.nodes["w:worker_01"]?.cls.includes("selected"), JSON.stringify([s.nodes["tool:Zoom_In_Tool"], s.nodes["w:worker_01"]?.cls]));
check("timeline click shows that operation's evidence", /Crop/.test(s.drawer) && await waitFor(`document.querySelector("#adv-drawer img")?.naturalWidth > 0`, 8000), s.drawer.slice(0, 120));
await evaluate(`document.querySelector('#adv-flow-host [data-node="tool:OCR_Tool"]').dispatchEvent(new MouseEvent("click", {bubbles: true})); true`);
check("clicking a tool node lists its recorded calls", /OCR · recorded calls so far/.test(await evaluate(`document.querySelector("#adv-drawer").textContent`)));
await evaluate(`(() => { const li = [...document.querySelectorAll("#adv-findings .adv-steps li[data-at]")][1]; li.click(); return true; })()`);
const jumped = await evaluate(`({t: window.StudioAdvisor.state.t, at: Number([...document.querySelectorAll("#adv-findings .adv-steps li[data-at]")].at(-1).dataset.at)})`);
check("clicking a finding seeks the replay to that event", Math.abs(jumped.t - jumped.at) < 1e-3, JSON.stringify(jumped));
// Switching methodology and demonstration during playback cancels the old replay.
await evaluate(`window.StudioAdvisor.restart(); window.StudioAdvisor.startPlayback(); true`);
await sleep(400);
await evaluate(`(() => { const s = document.querySelector('.adv-selectors select[data-slot="0"]'); s.value = "parallel"; s.dispatchEvent(new Event("change")); return true; })()`);
await ready(2); await sleep(600);
const switched = await view();
check("switching methodology during playback stops the old replay and loads the new runs", JSON.stringify(switched.methods) === JSON.stringify(["parallel", "e5-further"])
  && !(await evaluate(`window.StudioAdvisor.state.playing`)) && switched.runs[0] === representative(d1.recorded.parallel).run_id, JSON.stringify(switched));
await evaluate(`window.StudioAdvisor.startPlayback(); window.StudioAdvisor.select("spatial"); true`);
await ready(2); await sleep(1500);
const other = await view();
const d3 = demo(3).comparisons.adaptive.recorded;
check("switching demonstration during playback shows only the new demonstration", other.item === "spatial" && other.driving === representative(d3.raw).run_id
  && !(await evaluate(`window.StudioAdvisor.state.playing`)), JSON.stringify(other));
await evaluate(`window.StudioAdvisor.startPlayback(); document.querySelector('#view-switch [data-view="technical"]').click(); true`);
check("switching to Technical View stops the Advisor replay", await waitFor(`!document.body.classList.contains("advisor-mode") && !window.StudioAdvisor.state.playing`, 5000));
await evaluate(`document.querySelector('#view-switch [data-view="advisor"]').click(); true`);
check("returning to the Advisor View keeps the selected example", await waitFor(`document.body.classList.contains("advisor-mode") && window.StudioAdvisor.state.item.key === "spatial"`));
check("no console errors during replay-control tests", problems.length === 0, problems.join(" | "));

// ---- C. every demonstration --------------------------------------------------------------------
// Speculation (FIXTURE), scenario A.
await open({demo: "4", kind: "adopt"}); await ready(3);
await verifyComparison("speculation [adopt]", 4, "adopt", ["planning", "fixed-speculation", "e5-further"]);
const d4 = demo(4).comparisons.adopt.recorded;
await verifyAnimation("speculation E5 further", representative(d4["e5-further"]).run_id);
await seekSignal("^w:.*>planning$", "planning");
s = await snap();
check("speculation: Monte Carlo planning node active while plans are evaluated", s.nodes.planning?.cls.includes("active") && /EVALUATING/.test(s.nodes.planning.text), JSON.stringify(s.nodes.planning));
const specAt = await evaluate(`(() => { const t = window.StudioAdvisor.state.framework.t; const x = t.tools.find((y) => y.speculative); window.StudioAdvisor.seekT((x.start + x.end) / 2); return x.start; })()`);
s = await snap();
check("speculation: alternative branch shown running speculatively", s.nodes.spec?.cls.includes("active") && /ALTERNATIVE RUNNING/.test(s.nodes.spec.text) && /RUNNING ×1 \(speculative\)/.test(Object.entries(s.nodes).filter(([k]) => k.startsWith("tool:")).map(([, n]) => n.text).join(" ")), JSON.stringify(s.nodes.spec));
const adoptAt = await seekSignal("^spec>sched$", "adopt");
s = await snap();
check("speculation: adoption signal ★ at the recorded SPECULATIVE_RESULT_ADOPTED", adoptAt !== null && s.signals.some((x) => x.cls === "adopt") && /ADOPTED/.test(s.nodes.spec.text), JSON.stringify(s.nodes.spec));
check("speculation: FIXTURE provenance visible", /FIXTURE/.test(await evaluate(`document.querySelector(".adv-badge.evidence").textContent`)) && /scripted policy/.test(s.nodes.model.text));
await shot("08-speculative-branch-adoption", {label: "FIXTURE"});
// Scenario B: wasted speculative work.
await open({demo: "4", kind: "negative"}); await ready(3);
await verifyComparison("speculation [negative]", 4, "negative", ["raw", "fixed-speculation", "e5-further"]);
const cancelAt = await seekSignal("^spec>sched$", "cancel");
s = await snap();
check("negative control: cancellation signal ✕ for the unneeded alternative (backend already running)", cancelAt !== null && /cancel requested/.test(s.nodes.spec.text) && s.signals.some((x) => x.cls === "cancel" && true), JSON.stringify(s.nodes.spec));
check("negative control: Raw shown as fastest measured", /Fastest measured: Raw/.test(await evaluate(`document.querySelector("#adv-measured").textContent`)));
check("no console errors (speculation)", problems.length === 0, problems.join(" | "));
// Spatial reasoning: the detailed Raw recording.
await open({demo: "3"}); await ready(2);
await verifyComparison("spatial", 3, "adaptive", ["raw", "e5-further"]);
const spatial = await verifyAnimation("spatial Raw", representative(d3.raw).run_id, {multiStep: true, raw: true});
check("spatial: depth, grounding and Python tools appear as framework nodes", ["Depth_Estimation_Tool", "Visual_Grounding_Tool", "Python_Coding_Agent_Tool"].every((t) => spatial.seen[0].nodes[`tool:${t}`]));
await seekSignal("^w:worker_01>model$", "model", 3);
await shot("02-worker-processing-model-request");
check("spatial: worker in MODEL PROCESSING with the shared model interface active", /MODEL PROCESSING/.test((await snap()).nodes["w:worker_01"].text) && (await snap()).nodes.model.cls.includes("active"));
const nextAction = await evaluate(`(() => { const t = window.StudioAdvisor.state.framework.t; const obs = t.flow.filter((f) => f.type === "observation"); const o = obs[2];
  const next = t.flow.find((f) => f.at > o.at && f.type === "tool_request"); window.StudioAdvisor.seekT(next.at + 1e-4); return next.label; })()`);
s = await snap();
check("spatial: after an observation the worker selects its next action (narrated)", /ACTION SELECTED/.test(s.now) && s.now.includes(nextAction.split(" · ")[0]), s.now);
await shot("06-agent-selecting-next-action");
const grounding = await evaluate(`(() => { const t = window.StudioAdvisor.state.framework.t; const x = t.tools.find((y) => y.boxes && y.input_index === 2); window.StudioAdvisor.seekT(x.observed_at + 0.01); return x.label; })()`);
await waitFor(`document.querySelector("#adv-drawer .adv-overlay rect")`, 8000);
const prov = await evaluate(`document.querySelector("#adv-drawer figcaption")?.textContent || ""`);
check("spatial: grounding boxes drawn from recorded coordinates on the original image, dataset marks labelled", /returned by the grounding tool \(recorded coordinates\)/.test(prov) && /dataset annotations\), not tool output/.test(prov) && /image 2/.test(prov), prov);
await scrollTo("#adv-pane-flow");
await shot("05b-multi-image-grounding-evidence");
// Multi-agent: CountQA, shared SAM3.
await open({demo: "5"}); await ready(2);
await verifyComparison("multi-agent [countqa]", 5, "countqa0211", ["e5-further-1w", "e5-further-2w"]);
const d5 = demo(5).comparisons.countqa0211.recorded;
const ma = await verifyAnimation("multi-agent 2 workers", representative(d5["e5-further-2w"]).run_id, {workers: 2});
const maSig = ma.seen.flatMap((x) => x.signals);
check("multi-agent: both workers receive assignments", maSig.some((x) => x.path === "coordinator>w:worker_01") && maSig.some((x) => x.path === "coordinator>w:worker_02"));
check("multi-agent: both workers report to the coordinator independently", maSig.some((x) => x.path === "w:worker_01>coordinator") && maSig.some((x) => x.path === "w:worker_02>coordinator"));
check("multi-agent: recorded peer messages animated between workers", maSig.some((x) => x.cls === "peer"));
check("multi-agent: both workers in MODEL PROCESSING at the same time at least once", ma.seen.some((x) => /MODEL PROCESSING/.test(x.nodes["w:worker_01"]?.text) && /MODEL PROCESSING/.test(x.nodes["w:worker_02"]?.text)));
await seekSignal("^coordinator>w:worker_02$", "control");
await shot("01-coordinator-assigning-work");
const rq = recorded(representative(d5["e5-further-2w"]).run_id).tools.find((x) => x.queue > 0.5);
await evaluate(`window.StudioAdvisor.seekT(${rq.start - rq.queue / 2}); true`);
s = await snap();
const waiter = `w:${rq.agent}`; const runner = Object.keys(s.nodes).find((k) => k.startsWith("w:") && k !== waiter);
check("multi-agent: one worker waits for the shared SAM3 slot while the other executes", s.nodes[waiter]?.cls.includes("waiting") && /WAITING FOR RESOURCE/.test(s.nodes[waiter].text)
  && /EXECUTING TOOL/.test(s.nodes[runner]?.text || "") && /waiting 1/.test(s.nodes.sched.text), JSON.stringify([s.nodes[waiter], s.nodes[runner]?.text, s.nodes.sched.text]));
await shot("07-worker-waiting-for-shared-resource");
await seekSignal("^w:worker_0[12]>coordinator$", "report", 1);
await shot("09-reports-returning-to-coordinator");
check("no console errors (multi-agent)", problems.length === 0, problems.join(" | "));
await open({demo: "5", kind: "spar974"}); await ready(2);
await verifyComparison("multi-agent [spar]", 5, "spar974", ["e5-further-1w", "e5-further-2w"]);
await verifyAnimation("multi-agent Spar 2 workers", representative(demo(5).comparisons.spar974.recorded["e5-further-2w"]).run_id, {workers: 2});
// Visual search (extra).
await open({demo: "2"}); await ready(2);
await verifyComparison("visual search", 2, "adaptive", ["e5-further", "e5-further-2w"]);
const vs = await verifyAnimation("visual search E5 further", representative(demo(2).comparisons.adaptive.recorded["e5-further"]).run_id, {multiStep: true});
check("visual search: search queries return as observations", vs.seen.some((x) => /Text search: searched/.test(x.nodes["w:worker_01"]?.text || "")));
check("no console errors (search)", problems.length === 0, problems.join(" | "));
// Final answer and methodology comparison.
await open({demo: "1", kind: "fixed"}); await ready(2);
await evaluate(`window.StudioAdvisor.setTab("performance"); true`);
check("Performance comparison tab shows both timelines, headline and explanation", await waitFor(`!document.querySelector("#adv-pane-performance").classList.contains("hidden") && document.querySelectorAll("#adv-pane-performance .adv-tl").length === 2 && document.querySelector(".adv-why")`));
await scrollTo(".adv-tabs-wrap");
await shot("10-final-answer-and-methodology-comparison", {label: "CONTROLLED PLAN + REAL TOOLS"});

// ---- D. Monte Carlo, Technical View, viewer, themes, viewports --------------------------------
await open({section: "montecarlo"});
const mc = manifest.montecarlo.reference; const best = mc.rows.filter((r) => r.processes > 0).reduce((a, b) => (b.speedup_vs_in_process > a.speedup_vs_in_process ? b : a));
check("Monte Carlo: scaling chart with measured and ideal lines", await waitFor(`document.querySelectorAll(".adv-scaling circle").length === ${mc.rows.filter((r) => r.processes > 0).length}`));
check(`Monte Carlo: ${best.speedup_vs_in_process.toFixed(2)}× headline`, (await evaluate(`document.querySelector(".adv-mc").textContent`)).includes(`${best.speedup_vs_in_process.toFixed(2)}×`));
await open({demo: "1", kind: "fixed"}); await ready(2);
await evaluate(`document.querySelector(".adv-all").click(); true`);
check("“Show all events” opens the same run's full trace in Technical View", await waitFor(`!document.body.classList.contains("advisor-mode") && state.runId === ${JSON.stringify(e5.run_id)} && state.events.length > 20`, 20000));
await evaluate(`goLive(); true`); await sleep(600);
await shot("11-technical-view-full-details", {label: "CONTROLLED PLAN + REAL TOOLS"});
await open({demo: "3"}, {evaluator: false}); await ready(2); await sleep(400);
const viewerText = await evaluate(`document.querySelector("#advisor-view").textContent`);
check("viewer session: no evaluation outcomes", !/Correct|Incorrect|\d+\/\d+ correct/.test(viewerText) && viewerText.includes("Evaluation shown to evaluators"));
for (const [w, h] of [[1366, 768], [1600, 900], [1920, 1080]]) {
  await viewport(w, h);
  await open({demo: "5"}); await ready(2);
  await evaluate(`window.StudioAdvisor.seekT(8.0); true`);
  const lay = await evaluate(`(() => { const f = document.querySelector("#adv-flow-host .fw-svg").getBoundingClientRect(); return {top: f.top, bottom: f.bottom, width: f.width, inner: innerHeight,
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth, scale: f.width / 1200}; })()`);
  check(`${w}×${h}: framework readable (≥ 0.75 scale) and fully on screen after one scroll, no horizontal scroll`, lay.scale >= 0.75 && lay.overflow <= 1 && lay.bottom - lay.top <= lay.inner, JSON.stringify(lay));
  await scrollTo("#adv-pane-flow");
  await shot(`multi-agent-${w}x${h}`, {dir: "viewports"});
}
await viewport(1600, 900);
await open({demo: "4", kind: "adopt"}, {theme: "dark"}); await ready(3);
await seekSignal("^spec>sched$", "adopt");
check("dark theme renders the framework", (await evaluate(`document.documentElement.dataset.theme`)) === "dark");
await shot("speculation-dark", {dir: "viewports"});
check("no console errors (themes and viewports)", problems.length === 0, problems.join(" | "));

// ---- E. screen recordings (CDP screencast of actual browser rendering) ---------------------------
async function record(name, fragment, setup, seconds, n, label) {
  await open(fragment); await ready(n);
  await evaluate(setup);
  await scrollTo("#adv-pane-flow");
  const dir = join(OUT, "frames", name); mkdirSync(dir, {recursive: true});
  let count = 0;
  frameSink = (params) => { count += 1; writeFileSync(join(dir, `${String(count).padStart(4, "0")}.jpg`), Buffer.from(params.data, "base64")); };
  await send("Page.startScreencast", {format: "jpeg", quality: 70, maxWidth: 1280, maxHeight: 720, everyNthFrame: 2});
  await evaluate(`window.StudioAdvisor.restart(); window.StudioAdvisor.startPlayback(); true`);
  await sleep(seconds * 1000);
  await send("Page.stopScreencast"); frameSink = null;
  await evaluate(`window.StudioAdvisor.stopPlayback(); true`);
  check(`recording ${name}: ${count} frames of actual browser rendering`, count > 40, String(count));
  recordings.push({name, frames: `frames/${name}`, count, label});
}
await record("sequential-vs-parallel-sequential", {demo: "1", kind: "fixed"}, `window.StudioAdvisor.setFocus(0); true`, 12, 2, "CONTROLLED PLAN + REAL TOOLS");
await record("sequential-vs-parallel-further-e5", {demo: "1", kind: "fixed"}, `true`, 12, 2, "CONTROLLED PLAN + REAL TOOLS");
await record("speculation-adoption", {demo: "4", kind: "adopt"}, `true`, 14, 3, "FIXTURE");
await record("multi-agent", {demo: "5"}, `document.querySelector("#adv-speed").value = "2"; document.querySelector("#adv-speed").dispatchEvent(new Event("change")); true`, 26, 2, "REAL");
await record("spatial-multi-step", {demo: "3"}, `document.querySelector("#adv-speed").value = "2"; document.querySelector("#adv-speed").dispatchEvent(new Event("change")); true`, 30, 2, "REAL");
}

// ---- F. live execution (the page is connected before the run starts) -----------------------------
async function liveTest(tag, demoFragment, command, {timeout = 120000, expect}) {
  await open(demoFragment); await ready(demoFragment.demo === "4" ? 3 : 2);
  await evaluate(`document.querySelector('.adv-mode-right [data-mode="live"]').click(); true`);
  await waitFor(`document.querySelector("#adv-live-select")`, 5000);
  const before = await evaluate(`window.StudioAdvisor.state.liveRuns?.[0] || null`);
  check(`${tag}: browser connected to the live view before inference begins`, await evaluate(`document.body.classList.contains("advisor-mode") && window.StudioAdvisor.state.mode === "live"`));
  const child = spawn("bash", command, {cwd: ROOT, env: process.env, stdio: ["ignore", "pipe", "pipe"]});
  let output = ""; child.stdout.on("data", (c) => { output += c; }); child.stderr.on("data", (c) => { output += c; });
  const exited = new Promise((r) => child.on("exit", (code) => r(code)));
  const isNew = `(window.StudioAdvisor.state.live && window.StudioAdvisor.state.live.run_id !== ${JSON.stringify(before)} && window.StudioAdvisor.state.live.run_id.startsWith(${JSON.stringify(expect)}))`;
  const nodeText = (sel) => `(document.querySelector('#adv-flow-host [data-node="${sel}"]')?.textContent || "")`;
  const select = await evaluate(`(window.__liveSelect = document.querySelector("#adv-live-select"), true)`);
  check(`${tag}: new live run discovered while running`, await waitFor(`${isNew} && window.StudioAdvisor.state.live.timeline.status !== "COMPLETED"`, timeout));
  check(`${tag}: model-processing state appears during the live run (agent and model interface)`, await waitFor(`${isNew} && window.StudioAdvisor.state.live.timeline.status !== "COMPLETED"
    && /PROCESSING:/.test(${nodeText("model")}) && /MODEL PROCESSING/.test(${nodeText("w:worker_01")} + ${nodeText("coordinator")})`, timeout));
  await shot(`live-${tag.replace(/\W+/g, "-")}-model-processing`, {dir: "viewports"});
  check(`${tag}: a request signal or running tool appears during the live run`, await waitFor(`${isNew} && (document.querySelector("#adv-flow-host .fw-signal.request") || [...document.querySelectorAll("#adv-flow-host .fw-box.tool")].some((g) => g.classList.contains("active")))
    && window.StudioAdvisor.state.live.timeline.status !== "COMPLETED"`, timeout));
  await shot(`live-${tag.replace(/\W+/g, "-")}-tool-activity`, {dir: "viewports"});
  check(`${tag}: returned evidence arrives (observation in the worker card) before completion`, await waitFor(`${isNew} && /Latest: (?!—)/.test(${nodeText("w:worker_01")})`, timeout));
  check(`${tag}: the live run select menu is updated in place (not rebuilt)`, await evaluate(`window.__liveSelect === document.querySelector("#adv-live-select") && window.__liveSelect.isConnected`));
  const code = await Promise.race([exited, sleep(timeout).then(() => "timeout")]);
  check(`${tag}: live command exited 0`, code === 0, `${code} ${output.slice(-300).replace(/ticket=[^&\s]+/g, "ticket=<redacted>")}`);
  check(`${tag}: final result appears after completion`, await waitFor(`${isNew} && window.StudioAdvisor.state.live.timeline.status === "COMPLETED" && /“/.test(${nodeText("out")})
    && /Correct|Incorrect/.test(document.querySelector("#adv-answer").textContent)`, 30000));
  await shot(`live-${tag.replace(/\W+/g, "-")}-completed`, {dir: "viewports"});
  check(`${tag}: no console errors`, problems.length === 0, problems.join(" | "));
  return await evaluate(`window.StudioAdvisor.state.live.run_id`);
}
const live = [];
if (args["live-fixture"]) live.push({tag: "paced fixture", run: await liveTest("paced fixture", {demo: "4", kind: "adopt"},
  ["scripts/demos/04_planning_speculation.sh", "--live", "--method", "e5-further", "--kind", "adopt", "--pace", "2", "--no-browser"], {expect: "live_demo4_e5-further_w1_"})});
if (args["real-live"]) live.push({tag: "real Qwen", run: await liveTest("real Qwen", {demo: "1", kind: "adaptive"},
  ["scripts/demos/01_visual_dependency.sh", "--live", "--method", "e5-further", "--kind", "adaptive", "--no-browser"], {expect: "live_demo1_e5-further_w1_", timeout: 240000})});

// ---- G. live comparison against the original (scripts/demos/live_compare.sh) ------------------------
// The page opens the "Live vs original" view first; the command is started afterwards and the view must
// pick the new session up by itself, animate both runs while they execute, then compare them.
async function liveCompareTest(command, {timeout = 900000} = {}) {
  const tag = "live vs original";
  await open({session: "latest"});
  await waitFor(`window.StudioAdvisor.state.item?.key === "live-compare" && window.StudioAdvisor.state.sessions !== null`, 15000);
  const before = await evaluate(`window.StudioAdvisor.state.demo?.session?.id || null`);
  check(`${tag}: the Live vs original view is open before the command starts`, await evaluate(`document.querySelector('[data-item="live-compare"]')?.getAttribute("aria-pressed") === "true"`));
  const child = spawn("bash", command, {cwd: ROOT, env: process.env, stdio: ["ignore", "pipe", "pipe"]});
  let output = ""; child.stdout.on("data", (c) => { output += c; }); child.stderr.on("data", (c) => { output += c; });
  const exited = new Promise((r) => child.on("exit", (code) => r(code)));
  const S = `window.StudioAdvisor.state`;
  const isNew = `(${S}.demo?.session && ${S}.demo.session.id !== ${JSON.stringify(before)})`;
  const nodeText = (sel) => `(document.querySelector('#adv-flow-host [data-node="${sel}"]')?.textContent || "")`;
  const running = (m) => `(${isNew} && ${S}.mode === "live" && ${S}.live?.method === "${m}" && ${S}.live.timeline?.status !== "COMPLETED")`;
  check(`${tag}: the new session is picked up automatically and shown live`, await waitFor(`${isNew} && ${S}.mode === "live"`, 120000));
  const sessionId = await evaluate(`${S}.demo.session.id`);
  const first = await evaluate(`${S}.demo.session.runs[0].method`); const second = await evaluate(`${S}.demo.session.runs[1].method`);
  check(`${tag}: one run uses the chosen methodology and one the original (Raw, OFF)`, [first, second].sort().join() === ["e5-further", "raw"].sort().join(), `${first}, ${second}`);
  check(`${tag}: first run (${first}) shows model processing while it runs`, await waitFor(`${running(first)} && /PROCESSING:/.test(${nodeText("model")})`, 240000));
  await shot(`live-compare-1-${first}-model-processing`, {dir: "viewports", label: "LIVE"});
  check(`${tag}: first run shows a request signal or running tool`, await waitFor(`${running(first)} && (document.querySelector("#adv-flow-host .fw-signal.request") || [...document.querySelectorAll("#adv-flow-host .fw-box.tool")].some((g) => g.classList.contains("active")))`, 240000));
  check(`${tag}: progress line names the waiting second run`, /waiting its turn/.test(await evaluate(`document.querySelector("#adv-session-progress")?.textContent || ""`)));
  check(`${tag}: the view switches to the second run (${second}) while it runs`, await waitFor(running(second), timeout));
  check(`${tag}: second run shows model processing`, await waitFor(`${running(second)} && /PROCESSING:/.test(${nodeText("model")})`, 240000));
  const exec = await evaluate(`[...document.querySelectorAll("#adv-flow-host .fw-box")].filter((g) => /exec|sched|bypass/.test(g.dataset.node || "")).map((g) => g.textContent).join(" | ")`);
  if (second === "raw") check(`${tag}: the original run shows the scheduler bypassed`, /bypass/i.test(exec), exec);
  check(`${tag}: performance pane shows the finished run and the running run on one scale`, await waitFor(`${running(second)} && document.querySelectorAll("#adv-timelines .adv-tl").length === 2`, 60000));
  await shot(`live-compare-2-${second}-running`, {dir: "viewports", label: "LIVE"});
  const code = await Promise.race([exited, sleep(timeout).then(() => "timeout")]);
  check(`${tag}: command exited 0`, code === 0, `${code} ${output.slice(-400).replace(/ticket=[^&\s]+/g, "ticket=<redacted>")}`);
  check(`${tag}: terminal printed the comparison with the original`, /than the original/.test(output), output.slice(-600).replace(/ticket=[^&\s]+/g, "ticket=<redacted>"));
  check(`${tag}: "Compare with the original" appears when the session finishes`, await waitFor(`${isNew} && !document.querySelector("#adv-live-compare")?.classList.contains("hidden")`, 30000));
  await evaluate(`document.querySelector("#adv-live-compare").click(); true`);
  check(`${tag}: comparison opens in the Performance tab with both runs`, await waitFor(`${S}.mode === "replay" && ${S}.tab === "performance" && ${S}.data?.runs.length === 2
    && document.querySelectorAll("#adv-timelines .adv-tl").length === 2 && ${S}.framework`, 30000));
  const v = await view();
  check(`${tag}: the baseline is the original and the comparison is the chosen methodology`, /Original \(Raw · OFF\)/.test(v.headline[0] || "") && /Further/.test(v.headline[1] || ""), v.headline.join(" || "));
  check(`${tag}: headline states the measured ratio against the original`, /× (faster|slower) than (the original|Original)/.test(v.headline[1] || ""), v.headline[1]);
  check(`${tag}: both answers are scored after completion`, v.answers.length === 2 && v.answers.every((a) => /Correct|Incorrect/.test(a.eval)), JSON.stringify(v.answers));
  await scrollTo("#adv-pane-performance"); await shot("12-live-comparison-with-original", {label: "LIVE"});
  await evaluate(`window.StudioAdvisor.setTab("flow"); window.StudioAdvisor.restart(); true`);
  check(`${tag}: framework replay switch offers both live runs`, await evaluate(`[...document.querySelectorAll("#adv-driver button")].map((b) => b.textContent).join("|")`).then((t) => /Original/.test(t) && /Further/.test(t)));
  check(`${tag}: viewer sessions do not receive evaluation outcomes`, await (async () => {
    await open({session: sessionId}, {evaluator: false});
    await waitFor(`${S}.data?.runs.length === 2`, 20000);
    return !/Correct|Incorrect/.test(await evaluate(`document.querySelector("#advisor-view").textContent`));
  })());
  check(`${tag}: no console errors`, problems.length === 0, problems.join(" | "));
  return sessionId;
}
if (args["live-compare"]) live.push({tag: "live vs original", run: await liveCompareTest(["scripts/demos/live_compare.sh", "--dataset", "CountQA",
  "--sample-id", "countqa_0211_q2", "--method", "e5-further", "--workers", "2", "--no-browser"])});

const report = {generated_at: new Date().toISOString(), manifest_frozen_at: manifest.frozen_at, browser_checks: checks.length,
  browser_checks_passed: checks.filter((c) => c.ok).length, failures: checks.filter((c) => !c.ok), screenshots, recordings, live};
writeFileSync(join(OUT, ONLY_LIVE_COMPARE ? "browser-live-compare-report.json" : "browser-advisor-report.json"), JSON.stringify(report, null, 2));
console.log(`Advisor View: ${report.browser_checks_passed}/${report.browser_checks} checks · ${screenshots.length} screenshots · ${recordings.length} recordings · ${live.length} live run(s)`);
socket.close(); chrome.kill("SIGTERM");
process.exit(report.failures.length ? 1 : 0);
