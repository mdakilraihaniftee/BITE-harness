#!/usr/bin/env node
/*
 * Headless-Chrome verification of the advisor demonstrations in the Investigation Studio's Technical View.
 *
 *   STUDIO_VIEWER_TOKEN=... STUDIO_EVALUATOR_TOKEN=... node scripts/studio_demo_browser.mjs \
 *     --base http://127.0.0.1:PORT --manifest outputs/parsec_vl/demos/manifest.json --out <dir>
 *
 * Expectations come from the frozen manifest and the recorded run files, never from the UI.
 */
import {spawn} from "node:child_process";
import {mkdirSync, mkdtempSync, readFileSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {dirname, join} from "node:path";

const args = Object.fromEntries(process.argv.slice(2).reduce((pairs, value, index, all) => {
  if (value.startsWith("--")) pairs.push([value.slice(2), all[index + 1]]);
  return pairs;
}, []));
const BASE = args.base; const OUT = args.out; const TOKEN = process.env.STUDIO_VIEWER_TOKEN; const EVALUATOR = process.env.STUDIO_EVALUATOR_TOKEN;
if (!BASE || !OUT || !args.manifest || !TOKEN || !EVALUATOR) { console.error("Need --base, --manifest, --out and both tokens"); process.exit(2); }
const manifest = JSON.parse(readFileSync(args.manifest, "utf8"));
const runsDir = join(dirname(args.manifest), "runs");
mkdirSync(join(OUT, "screenshots"), {recursive: true});

const profile = mkdtempSync(join(tmpdir(), "studio-demo-"));
const chrome = spawn(args.chrome || "google-chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "--window-size=1600,1000", "about:blank"], {stdio: ["ignore", "ignore", "pipe"]});
process.on("exit", () => { if (!chrome.killed) chrome.kill("SIGTERM"); });
const wsUrl = await new Promise((resolve, reject) => {
  let buffer = "";
  chrome.stderr.on("data", (chunk) => { buffer += chunk; const m = /DevTools listening on (ws:\/\/\S+)/.exec(buffer); if (m) resolve(m[1]); });
  setTimeout(() => reject(new Error("Chrome did not start")), 20000);
});
const page = (await (await fetch(`http://127.0.0.1:${new URL(wsUrl).port}/json/list`)).json()).find((t) => t.type === "page");
const socket = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve) => socket.addEventListener("open", resolve, {once: true}));
let nextId = 0; const pending = new Map(); let problems = [];
socket.addEventListener("message", (message) => {
  const data = JSON.parse(message.data);
  if (data.id && pending.has(data.id)) { const {resolve, reject} = pending.get(data.id); pending.delete(data.id); if (data.error) reject(new Error(data.error.message)); else resolve(data.result); }
  else if (data.method === "Runtime.exceptionThrown") problems.push(`exception: ${data.params.exceptionDetails.exception?.description || data.params.exceptionDetails.text}`);
  else if (data.method === "Runtime.consoleAPICalled" && data.params.type === "error") problems.push(`console.error: ${data.params.args.map((a) => a.value ?? a.description).join(" ")}`);
  else if (data.method === "Log.entryAdded" && data.params.entry.level === "error" && !/favicon/.test(data.params.entry.url || "")) problems.push(`log: ${data.params.entry.text} ${data.params.entry.url || ""}`);
});
const send = (method, params = {}) => new Promise((resolve, reject) => { const id = ++nextId; pending.set(id, {resolve, reject}); socket.send(JSON.stringify({id, method, params})); });
const evaluate = async (expression) => {
  const result = await send("Runtime.evaluate", {expression, awaitPromise: true, returnByValue: true});
  if (result.exceptionDetails) throw new Error(`${expression.slice(0, 80)}: ${result.exceptionDetails.exception?.description}`);
  return result.result.value;
};
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
async function waitFor(expression, timeout = 15000) { const end = Date.now() + timeout; while (Date.now() < end) { if (await evaluate(expression).catch(() => false)) return true; await sleep(150); } return false; }
await send("Page.enable"); await send("Runtime.enable"); await send("Log.enable");
await send("Emulation.setDeviceMetricsOverride", {width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false});

const checks = []; const screenshots = [];
function check(name, ok, detail = "") { checks.push({name, ok: Boolean(ok), detail}); if (!ok) console.log(`FAIL ${name}${detail ? ` — ${String(detail).slice(0, 300)}` : ""}`); return Boolean(ok); }
async function ticket(evaluator) {
  const headers = {"X-Studio-Token": TOKEN, "Content-Type": "application/json"};
  if (evaluator) headers["X-Studio-Evaluator-Token"] = EVALUATOR;
  const response = await fetch(`${BASE}/api/launch-tickets`, {method: "POST", headers, body: JSON.stringify({ttl_seconds: 120, ...(evaluator ? {scopes: ["evaluator"]} : {})})});
  return (await response.json()).ticket;
}
let loads = 0;
async function open(fragment = {}, {evaluator = true, theme = "light"} = {}) {
  await send("Page.navigate", {url: `${BASE}/health?blank=${loads}`}); await sleep(300);
  problems = [];
  await evaluate(`localStorage.setItem("studio.theme", ${JSON.stringify(theme)}); localStorage.setItem("studio.flowAnimation", "off"); true`);
  loads += 1;
  // This suite checks the complete Studio, so it opens the Technical View (the Advisor View has its own suite).
  await send("Page.navigate", {url: `${BASE}/?view=${loads}#${new URLSearchParams({ticket: await ticket(evaluator), view: "technical", ...fragment})}`});
  await waitFor(`typeof state !== "undefined" && state.connected && window.StudioDemos?.state.manifest`, 20000);
}
async function shot(name, selector = null, label = "REAL") {
  await evaluate("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 300))))");
  await evaluate(`document.querySelectorAll(".replay-bar").forEach((n) => { n.style.visibility = "hidden"; }); true`);
  const clip = selector ? await evaluate(`(() => { const n = document.querySelector(${JSON.stringify(selector)}); if (!n) return null; n.scrollIntoView(); const r = n.getBoundingClientRect(); return {x: r.x + scrollX, y: r.y + scrollY, width: Math.max(1, r.width), height: Math.max(1, Math.min(r.height, 4200)), scale: 1}; })()`) : null;
  const result = await send("Page.captureScreenshot", {format: "png", captureBeyondViewport: Boolean(clip), ...(clip ? {clip} : {})});
  await evaluate(`document.querySelectorAll(".replay-bar").forEach((n) => { n.style.visibility = ""; }); true`);
  const bytes = Buffer.from(result.data, "base64"); const file = join("screenshots", `${name}.png`);
  writeFileSync(join(OUT, file), bytes);
  check(`screenshot ${name}`, bytes.readUInt32BE(0) === 0x89504e47 && bytes.length > 6000, `${bytes.length} bytes`);
  screenshots.push({name, file, label});
}
const readJson = (path) => JSON.parse(readFileSync(path, "utf8"));
const answer = (v) => (v === null || v === undefined ? "—" : typeof v === "object" ? JSON.stringify(v) : String(v));

// ---- every demonstration, comparison and recorded methodology --------------------------
await open();
check("demo panel visible with seven entries", await waitFor(`document.querySelectorAll("#demo-nav button").length === 7 && !document.querySelector("#demo-panel").classList.contains("hidden")`));
await shot("01-demonstration-selector", "#demo-panel");
const records = [];
for (const demo of manifest.demos) {
  for (const [kind, comparison] of Object.entries(demo.comparisons)) {
    problems = [];
    await evaluate(`window.StudioDemos.select(${demo.id}, {kind: ${JSON.stringify(kind)}}); true`);
    check(`demo ${demo.id} [${kind}]: title and comparison type`, await waitFor(`document.querySelector("#demo-body h3")?.textContent === ${JSON.stringify(`${demo.id}. ${demo.title}`)}
      && document.querySelector(".demo-type")?.textContent.includes(${JSON.stringify(comparison.comparison_type === "fixed_workload" ? "Fixed-workload" : "Natural adaptive")})`));
    const rows = await evaluate(`[...document.querySelectorAll(".demo-methods tbody tr")].map((tr) => ({m: tr.dataset.method, recorded: !tr.querySelector("input").disabled, trials: tr.children[2].textContent}))`);
    for (const [method, value] of Object.entries(comparison.recorded)) {
      const row = rows.find((r) => r.m === method);
      check(`demo ${demo.id} [${kind}] ${method}: listed as recorded with ${value.trials} trial(s)`, row && row.recorded && row.trials.startsWith(String(value.trials)), JSON.stringify(row));
    }
    check(`demo ${demo.id} [${kind}]: unrecorded methodologies are not shown as executed`,
      rows.filter((r) => !r.recorded).every((r) => !(r.m in comparison.recorded)));
    // Replay of every recorded methodology (first recording) loads exactly that run.
    for (const [method, value] of Object.entries(comparison.recorded)) {
      const run = value.runs[0];
      await evaluate(`document.querySelector('.demo-methods tr[data-method=${JSON.stringify(method)}] td:last-child button').click(); true`);
      const loaded = await waitFor(`state.runId === ${JSON.stringify(run.run_id)} && state.events.length > 0`, 20000);
      await evaluate(`goLive(); true`);
      const ok = await waitFor(`document.querySelector("#final-value").textContent === ${JSON.stringify(answer(run.final_answer))}`, 10000);
      const final = await evaluate(`document.querySelector("#final-value").textContent`);
      records.push({demo: demo.id, kind, method, run_id: run.run_id, passed: check(`demo ${demo.id} [${kind}] ${method}: replay loads ${run.run_id} with its final answer`, loaded && ok, final)});
    }
    // Side-by-side comparison of the default methodologies.
    const defaults = (comparison.default || []).filter((m) => m in comparison.recorded);
    if (defaults.length >= 2) {
      await evaluate(`window.StudioDemos.select(${demo.id}, {kind: ${JSON.stringify(kind)}, compare: ${JSON.stringify(defaults)}}); true`);
      const shown = await waitFor(`document.querySelectorAll(".demo-column").length === ${defaults.length}`, 20000);
      const columns = await evaluate(`[...document.querySelectorAll(".demo-column")].map((c) => ({run: c.dataset.run, rects: c.querySelectorAll("svg rect").length,
        facts: Object.fromEntries([...c.querySelectorAll("dt")].map((dt) => [dt.textContent, dt.nextElementSibling.textContent]))}))`);
      check(`demo ${demo.id} [${kind}]: ${defaults.length} columns side by side`, shown, JSON.stringify(columns.map((c) => c.run)));
      defaults.forEach((method, i) => {
        const run = comparison.recorded[method].runs[0]; const column = columns[i] || {facts: {}};
        check(`demo ${demo.id} [${kind}] compare ${method}: run identity, final answer, timeline`,
          column.run === run.run_id && column.facts["Final answer"] === answer(run.final_answer) && column.rects > 0, JSON.stringify(column).slice(0, 300));
        const evaluation = run.evaluation?.correct;
        if (evaluation !== null && evaluation !== undefined) {
          check(`demo ${demo.id} [${kind}] compare ${method}: evaluation shown to evaluator`, column.facts.Evaluation?.startsWith(evaluation ? "Correct" : "Incorrect"), column.facts.Evaluation);
        }
      });
    }
    check(`demo ${demo.id} [${kind}]: no console errors`, problems.length === 0, problems.join(" | "));
  }
}

// ---- deep links from the launcher ----------------------------------------------------------
const d1 = manifest.demos[0];
await open({demo: "1", kind: "fixed", compare: "sequential,critical-path,e5-further"});
check("deep link opens the fixed-workload comparison", await waitFor(`document.querySelectorAll(".demo-column").length === 3`, 20000));
await shot("02-raw-vs-optimized-comparison", "#demo-compare");
await open({demo: "1", kind: "adaptive", compare: "raw,e5-further"});
check("deep link opens the adaptive comparison", await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000));
await shot("04-parallel-execution-timeline", "#demo-compare");
await open({demo: "1", kind: "adaptive", method: "e5-further"});
const d1run = d1.comparisons.adaptive.recorded["e5-further"].runs[0].run_id;
check("deep link with a methodology opens its replay", await waitFor(`state.runId === ${JSON.stringify(d1run)}`, 20000));
await evaluate(`goLive(); true`); await sleep(800);
await shot("03-dependency-aware-visual-investigation", "main");
await evaluate(`(() => { const e = state.events.find((x) => x.event_type === "TOOL_CALL_COMPLETED" && x.tool_name === "Visual_Grounding_Tool"); if (e) selectEvent(e.event_id); return true; })()`);
await sleep(1200);
check("grounding evidence renders the original image with its box", await waitFor(`document.querySelectorAll(".evidence-panel img").length > 0`, 10000));
await shot("05-grounding-and-crop-evidence", ".evidence-panel");
await evaluate(`document.querySelector("#parsec-panel").open = true; true`);
await shot("15-plan-dag-parsec-panel", "#parsec-panel");

// ---- remaining required screenshots ----------------------------------------------------------
const pick = (id, kind, method) => manifest.demos.find((d) => d.id === id)?.comparisons[kind]?.recorded[method]?.runs[0]?.run_id;
async function runShot(name, id, kind, method, selector, extra = "") {
  const run = pick(id, kind, method);
  if (!run) { check(`${name}: recording available`, false); return; }
  await open({demo: String(id), kind, method});
  await waitFor(`state.runId === ${JSON.stringify(run)} && state.events.length > 0`, 20000);
  await evaluate(`goLive(); ${extra} true`); await sleep(900);
  await shot(name, selector);
}
await runShot("06-visual-search-investigation", 2, "adaptive", "e5-further", "main");
await runShot("07-search-evidence-sources", 2, "adaptive", "e5-further", "#search-evidence");
await runShot("08-multi-image-spatial-reasoning", 3, "adaptive", "raw", "#dataset-evidence");
await runShot("09-depth-or-camera-evidence", 3, "adaptive", "raw", "#evidence-panel, .evidence-panel, #story-view", `
  (() => { const e = [...state.events].reverse().find((x) => x.event_type === "TOOL_CALL_COMPLETED" && /Depth|Camera/.test(x.tool_name || "")); if (e) selectEvent(e.event_id); })();`);
await open({demo: "4", kind: "adopt", compare: "planning,fixed-speculation,e5-further"});
await waitFor(`document.querySelectorAll(".demo-column").length === 3`, 20000);
await shot("10-monte-carlo-planning-and-speculation-adoption", "#demo-compare", "FIXTURE");
await open({demo: "4", kind: "negative", compare: "raw,fixed-speculation,e5-further"});
await waitFor(`document.querySelectorAll(".demo-column").length === 3`, 20000);
await shot("12-speculative-branch-pruning-negative-control", "#demo-compare", "FIXTURE");
await runShot("11-speculative-adoption-replay", 4, "adopt", "e5-further", "#parsec-panel", `document.querySelector("#parsec-panel").open = true;`);
const demo5 = manifest.demos.find((d) => d.id === 5);
const workerKinds = Object.keys(demo5?.comparisons || {});
if (workerKinds.length) {
  const contention = workerKinds.includes("countqa0211") ? "countqa0211" : workerKinds[0];
  const workers = demo5.comparisons[contention];
  await open({demo: "5", kind: contention, compare: (workers.default || []).join(",")});
  await waitFor(`document.querySelectorAll(".demo-column").length === ${(workers.default || []).length}`, 20000);
  await shot("13-budget-and-resource-management", "#demo-compare");
  await runShot("14-multi-agent-coordinator-and-workers", 5, workerKinds[0], demo5.comparisons[workerKinds[0]].primary, "main");
}
await runShot("16-final-benchmark-evaluation", 3, "adaptive", "raw", "#answer-strip");
await open({section: "montecarlo"});
check("Monte Carlo view shows the measured rows and chart", await waitFor(`document.querySelectorAll("#demo-body table tbody tr").length >= 6 && document.querySelector(".demo-scaling circle")`, 15000));
await shot("17-monte-carlo-scaling", "#demo-panel", "SYNTHETIC");
await open({section: "summary"});
check("performance summary lists the seven historical results", await waitFor(`document.querySelectorAll("#demo-body table")[0]?.querySelectorAll("tbody tr").length === 7`, 15000));
await shot("18-performance-summary", "#demo-panel");
await open({demo: "3", kind: "adaptive", compare: "raw,e5-further"}, {theme: "light"});
await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000);
await shot("19-light-theme", null);
await open({demo: "3", kind: "adaptive", compare: "raw,e5-further"}, {theme: "dark"});
await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000);
await shot("20-dark-theme", null);

// ---- viewer session: no evaluation outcomes ---------------------------------------------
await open({demo: "3", kind: "adaptive", compare: "raw,e5-further"}, {evaluator: false});
await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000);
const viewer = await evaluate(`({manifestHasEvaluation: JSON.stringify(window.StudioDemos.state.manifest).includes('"evaluation"'),
  text: [...document.querySelectorAll(".demo-column dd")].map((d) => d.textContent).join("|")})`);
check("viewer receives no evaluation outcomes", !viewer.manifestHasEvaluation && viewer.text.includes("Shown to evaluators after completion")
  && !/\|Correct|\|Incorrect/.test(viewer.text), viewer.text.slice(0, 200));
const api = await fetch(`${BASE}/api/demos`);
check("demo API requires authentication", api.status === 401, String(api.status));

// ---- rapid switching across demonstrations and methodologies ------------------------------
await open();
await evaluate(`(() => { const S = window.StudioDemos; S.select(1, {kind: "fixed", compare: ["sequential", "e5-further"]}); S.select(4, {kind: "adopt", compare: ["planning", "e5-further"]});
  S.select(2); S.select(3, {kind: "adaptive", compare: ["raw", "e5-further"]}); return true; })()`);
await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000); await sleep(2500);
const fast = await evaluate(`({title: document.querySelector("#demo-body h3").textContent, runs: [...document.querySelectorAll(".demo-column")].map((c) => c.dataset.run)})`);
const d3 = manifest.demos.find((d) => d.id === 3).comparisons.adaptive.recorded;
check("rapid demonstration switching keeps only the last selection", fast.title.startsWith("3.") && fast.runs[0] === d3.raw.runs[0].run_id
  && fast.runs[1] === d3["e5-further"].runs[0].run_id, JSON.stringify(fast));
const fixedRuns = manifest.demos[0].comparisons.fixed?.recorded || {};
const sequence = Object.values(fixedRuns).map((v) => v.runs[0].run_id).slice(0, 4).concat([d3.raw.runs[0].run_id]);
await evaluate(`(() => { for (const id of ${JSON.stringify(sequence)}) { state.pendingRun = null; loadRun(id); } return true; })()`);
await waitFor(`state.runId === ${JSON.stringify(sequence.at(-1))} && state.events.length > 0`, 20000); await sleep(2500);
const rapidRun = await evaluate(`({run: state.runId, dataset: document.querySelector("#as-dataset").textContent})`);
check("rapid methodology switching shows only the last run", rapidRun.run === sequence.at(-1) && rapidRun.dataset.includes("SparBench"), JSON.stringify(rapidRun));
check("no console errors during switching", problems.length === 0, problems.join(" | "));

// ---- phone width ---------------------------------------------------------------------------
await send("Emulation.setDeviceMetricsOverride", {width: 390, height: 844, deviceScaleFactor: 1, mobile: true});
await open({demo: "1", kind: "fixed", compare: "sequential,e5-further"});
await waitFor(`document.querySelectorAll(".demo-column").length === 2`, 20000);
check("phone width: no horizontal page scroll", (await evaluate(`document.documentElement.scrollWidth - document.documentElement.clientWidth`)) <= 1);

const report = {generated_at: new Date().toISOString(), manifest_frozen_at: manifest.frozen_at, demonstrations: manifest.demos.length,
  methodology_replays_checked: records.length, methodology_replays_passed: records.filter((r) => r.passed).length,
  browser_checks: checks.length, browser_checks_passed: checks.filter((c) => c.ok).length, failures: checks.filter((c) => !c.ok),
  replays: records, screenshots};
writeFileSync(join(OUT, "browser-demo-report.json"), JSON.stringify(report, null, 2));
console.log(`${report.browser_checks_passed}/${report.browser_checks} checks · replays ${report.methodology_replays_passed}/${report.methodology_replays_checked}`);
socket.close(); chrome.kill("SIGTERM");
process.exit(report.failures.length ? 1 : 0);
