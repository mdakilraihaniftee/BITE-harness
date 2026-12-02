#!/usr/bin/env node
/*
 * Headless-Chrome verification of a frozen benchmark suite in the Investigation Studio.
 *
 *   STUDIO_VIEWER_TOKEN=... STUDIO_EVALUATOR_TOKEN=... node scripts/studio_benchmark_browser.mjs \
 *     --base http://127.0.0.1:PORT --suite-dir outputs/parsec_vl/benchmarks/bm654 --out <dir>
 *
 * Expectations are read from the suite's own files (selected_examples.json, status.json,
 * run final_result.json), never from the UI. For every selected example it checks the
 * explorer (discoverability, sample identity, ordered images, task format, launch
 * command, sealed ground truth). For every final run it checks the run view (benchmark
 * and example association, final answer, ordered gallery, search sources, story,
 * PARSEC panel, evaluator reference and official evaluation, early-replay sealing).
 * Writes browser-benchmark-report.json (one record per example and per run) and
 * screenshots. Tokens come from the environment and are never printed.
 */
import {spawn} from "node:child_process";
import {existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

const args = Object.fromEntries(process.argv.slice(2).reduce((pairs, value, index, all) => {
  if (value.startsWith("--")) pairs.push([value.slice(2), all[index + 1]]);
  return pairs;
}, []));
const BASE = args.base;
const SUITE = args["suite-dir"];
const OUT = args.out || join(SUITE, "browser");
const LIMIT_RUNS = Number(args["max-runs"] || 1e9);
// Sharding: --shard K --shards N checks every N-th benchmark (examples and runs together),
// so the per-benchmark checks are identical to an unsharded run. Shard 0 also runs the
// suite-wide checks (catalog, rapid switching, screenshots, phone layout).
const SHARDS = Number(args.shards || 1);
const SHARD = Number(args.shard || 0);
const PRIMARY = SHARD === 0;
const TOKEN = process.env.STUDIO_VIEWER_TOKEN;
const EVALUATOR = process.env.STUDIO_EVALUATOR_TOKEN;
if (!BASE || !SUITE || !TOKEN || !EVALUATOR) { console.error("Need --base, --suite-dir and both Studio tokens"); process.exit(2); }
mkdirSync(join(OUT, "screenshots"), {recursive: true});
// Retry transient connection failures (several Chrome instances may start at once).
async function fetchRetry(url, options = {}, attempts = 5) {
  for (let attempt = 1; ; attempt += 1) {
    try { return await fetch(url, options); } catch (error) {
      if (attempt >= attempts) throw error;
      await new Promise((resolve) => setTimeout(resolve, 300 * attempt));
    }
  }
}
const read = (path, fallback = null) => { try { return JSON.parse(readFileSync(path, "utf8")); } catch { return fallback; } };

// ---- expectations from the suite files ----------------------------------------------
const manifest = read(join(SUITE, "manifest.json"));
const datasets = Object.keys(manifest.datasets);
const expectations = datasets.map((dataset) => {
  const selection = read(join(SUITE, dataset, "selected_examples.json"), {examples: []});
  const status = read(join(SUITE, dataset, "status.json"), {examples: {}});
  const finals = [];
  for (const example of selection.examples) {
    const attempts = (status.examples[String(example.row_position)]?.attempts || [])
      .filter((a) => ["COMPLETED", "FAILED", "BUDGET_EXHAUSTED", "TIMED_OUT"].includes(a.state));
    const last = attempts.at(-1);
    if (!last) continue;
    const runDir = join(SUITE, "runs", last.run_id);
    const final = read(join(runDir, "final_result.json"), {});
    const events = existsSync(join(runDir, "events.jsonl")) ? readFileSync(join(runDir, "events.jsonl"), "utf8") : "";
    const searchCalls = (events.match(/"event_type": "TOOL_CALL_REQUESTED"[^\n]*"tool_name": "(Text_Search_Tool|Webpage_Visit_Tool|Image_Search_Tool)"/g) || []).length;
    finals.push({run_id: last.run_id, state: last.state, row: example.row_position, sample: example.official_sample_id,
      images: example.image_count, final: final.final_answer ?? null, search: searchCalls,
      published: existsSync(join(SUITE, "runs", ".references", `${last.run_id}.evaluation.json`))});
  }
  return {dataset, selection, finals};
});
const mine = expectations.filter((_, index) => index % SHARDS === SHARD);

// ---- Chrome ------------------------------------------------------------------------
const profile = mkdtempSync(join(tmpdir(), "studio-bench-"));
const chrome = spawn(args.chrome || "google-chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`,
  "--no-first-run", "--no-default-browser-check", "--hide-scrollbars", "--window-size=1600,1000", "about:blank"], {stdio: ["ignore", "ignore", "pipe"]});
process.on("exit", () => { if (!chrome.killed) chrome.kill("SIGTERM"); });
const wsUrl = await new Promise((resolve, reject) => {
  let buffer = "";
  chrome.stderr.on("data", (chunk) => { buffer += chunk; const match = /DevTools listening on (ws:\/\/\S+)/.exec(buffer); if (match) resolve(match[1]); });
  setTimeout(() => reject(new Error("Chrome did not start")), 20000);
});
const port = new URL(wsUrl).port;
const page = (await (await fetchRetry(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.type === "page");
const socket = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve) => socket.addEventListener("open", resolve, {once: true}));
let nextId = 0; const pending = new Map(); let problems = [];
socket.addEventListener("message", (message) => {
  const data = JSON.parse(message.data);
  if (data.id && pending.has(data.id)) { const {resolve, reject} = pending.get(data.id); pending.delete(data.id); if (data.error) reject(new Error(data.error.message)); else resolve(data.result); }
  else if (data.method === "Runtime.exceptionThrown") problems.push(`exception: ${data.params.exceptionDetails.exception?.description || data.params.exceptionDetails.text}`);
  else if (data.method === "Runtime.consoleAPICalled" && data.params.type === "error") problems.push(`console.error: ${data.params.args.map((a) => a.value ?? a.description).join(" ")}`);
  else if (data.method === "Log.entryAdded" && data.params.entry.level === "error" && !/favicon/.test(data.params.entry.url || "")) problems.push(`log: ${data.params.entry.text}`);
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

const checks = [];
function check(name, condition, detail = "") { checks.push({name, ok: Boolean(condition), detail}); if (!condition) console.log(`FAIL ${name}${detail ? ` — ${String(detail).slice(0, 300)}` : ""}`); return Boolean(condition); }
async function ticket(evaluator) {
  const headers = {"X-Studio-Token": TOKEN, "Content-Type": "application/json"};
  if (evaluator) headers["X-Studio-Evaluator-Token"] = EVALUATOR;
  const response = await fetchRetry(`${BASE}/api/launch-tickets`, {method: "POST", headers, body: JSON.stringify({ttl_seconds: 120, ...(evaluator ? {scopes: ["evaluator"]} : {})})});
  if (!response.ok) throw new Error(`ticket ${response.status}`);
  return (await response.json()).ticket;
}
let loads = 0;
async function openStudio({run = null, evaluator = false, theme = "light"} = {}) {
  // Leave the previous Studio page through a script-free same-origin page, then reset the
  // problem log, so errors emitted while the old page unloads are not charged to this run.
  await send("Page.navigate", {url: `${BASE}/health?blank=${loads}`}); await sleep(400);
  problems = [];
  await evaluate(`localStorage.setItem("studio.theme", ${JSON.stringify(theme)}); localStorage.setItem("studio.flowAnimation", "off"); true`);
  const fragment = new URLSearchParams({ticket: await ticket(evaluator), ...(run ? {run} : {})}).toString();
  loads += 1;
  await send("Page.navigate", {url: `${BASE}/?view=${loads}#${fragment}`});
  await waitFor(`typeof state !== "undefined" && state.connected`, 20000);
}
async function shot(name, selector = null, label = "REAL") {
  await evaluate("new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 200))))");
  const clip = selector ? await evaluate(`(() => { const n = document.querySelector(${JSON.stringify(selector)}); if (!n) return null; const r = n.getBoundingClientRect(); return {x: r.x + scrollX, y: r.y + scrollY, width: Math.max(1, r.width), height: Math.max(1, Math.min(r.height, 4000)), scale: 1}; })()`) : null;
  await evaluate(`document.querySelectorAll(".replay-bar").forEach((n) => { n.style.visibility = "hidden"; }); true`);
  const result = await send("Page.captureScreenshot", {format: "png", captureBeyondViewport: Boolean(clip), ...(clip ? {clip} : {})});
  await evaluate(`document.querySelectorAll(".replay-bar").forEach((n) => { n.style.visibility = ""; }); true`);
  const bytes = Buffer.from(result.data, "base64");
  const file = join("screenshots", `${name}.png`);
  writeFileSync(join(OUT, file), bytes);
  check(`screenshot ${name}`, bytes.readUInt32BE(0) === 0x89504e47 && bytes.length > 6000, `${bytes.length} bytes`);
  screenshots.push({name, file, label, selector});
}
const screenshots = [];
const exampleRecords = []; const runRecords = [];
const groupOf = (spec) => spec.tier === "TABLE1" ? spec.domain : (spec.tier === "EXTENDED" || spec.tier === "SUBSET") ? "extended" : "additional";

// ---- A. explorer: every selected example ---------------------------------------------
await openStudio({evaluator: false});
check(`explorer catalog loads${PRIMARY ? "" : ` (shard ${SHARD})`}`, await waitFor(`document.querySelectorAll(".bench-card").length > 0`, 30000));
if (PRIMARY) {
  const coverageText = await evaluate(`document.querySelector("#bench-coverage").textContent`);
  const table1 = Object.values(manifest.datasets).filter((d) => d.tier === "TABLE1").length;
  check(`coverage overview shows Table 1 ${table1}/22`, coverageText.includes(`Table 1 benchmarks ${table1}/22`), coverageText);
  await shot("01-benchmark-explorer", "#bench-explorer");
}
for (const {dataset, selection} of mine) {
  const spec = manifest.datasets[dataset];
  const group = groupOf(spec);
  problems = [];
  await evaluate(`[...document.querySelectorAll(".bench-domain")].find((b) => b.textContent.startsWith(${JSON.stringify({
    perception: "Grounded Perception", search: "Visual Search", vqa: "General VQA", spatial: "Spatial Reasoning", extended: "Extended Benchmarks", additional: "Additional"}[group])}))?.click(); true`);
  const found = await waitFor(`Boolean(document.querySelector('.bench-card[data-dataset=${JSON.stringify(dataset)}]'))`, 8000);
  check(`${dataset}: discoverable in explorer group ${group}`, found);
  await evaluate(`document.querySelector('.bench-card[data-dataset=${JSON.stringify(dataset)}]')?.click(); true`);
  const rows = selection.examples.length;
  check(`${dataset}: all ${rows} prepared examples listed`, await waitFor(`document.querySelectorAll("#bench-examples tbody tr").length === ${Math.min(rows, 25)}`, 15000));
  if (PRIMARY && dataset === "ODinW13_bbox_val_qwen3") await shot("02-grounded-perception-selection", "#bench-explorer");
  for (const [index, example] of selection.examples.entries()) {
    if (index >= 25) break;
    const before = problems.length;
    const ok = [];
    await evaluate(`[...document.querySelectorAll("#bench-examples tbody tr")].find((tr) => tr.dataset.row === "${example.row_position}")?.querySelector("button").click(); true`);
    // The first preview of a dataset parses its table on the Studio (about 13 s alone for the
    // 1 GB embedded-image MMSI table, longer while other shards parse theirs); later previews
    // hit the Studio's table cache and keep the 30 s limit.
    ok.push(check(`${dataset} row ${example.row_position}: preview shows official sample`, await waitFor(
      `document.querySelector("#bench-preview h4")?.textContent.endsWith("official sample ${example.official_sample_id}")`,
      index === 0 ? 120000 : 30000)));
    const facts = await evaluate(`(() => { const p = document.querySelector("#bench-preview"); return {images: p.querySelectorAll(".bench-image").length,
      labels: [...p.querySelectorAll(".bench-image figcaption")].map((n) => n.textContent), text: p.textContent,
      command: p.querySelector("#bench-command")?.value || "", gt: p.textContent.includes("Sealed — never shown before inference")}; })()`);
    ok.push(check(`${dataset} row ${example.row_position}: ${example.image_count} ordered input image(s)`, facts.images === example.image_count
      && facts.labels.every((label, i) => label === `Image ${i + 1}`), JSON.stringify(facts.labels)));
    ok.push(check(`${dataset} row ${example.row_position}: prompt identity and format`, facts.text.includes(example.formatted_prompt_hash.slice(0, 16))
      && facts.text.includes(example.answer_format)));
    ok.push(check(`${dataset} row ${example.row_position}: benchmark-aware launch command`, facts.command.endsWith(`run_studio_dataset_task.sh ${dataset} ${example.row_position}`)
      && !/FSC147_val/.test(dataset === "FSC147_val" ? "" : facts.command), facts.command));
    ok.push(check(`${dataset} row ${example.row_position}: ground truth sealed in preview`, facts.gt));
    ok.push(check(`${dataset} row ${example.row_position}: no console errors`, problems.length === before, problems.slice(before).join(" | ")));
    exampleRecords.push({dataset, row_position: example.row_position, official_sample_id: example.official_sample_id, passed: ok.every(Boolean)});
  }
}

// ---- B. every final run --------------------------------------------------------------
const finals = expectations.flatMap(({dataset, finals}) => finals.map((f) => ({dataset, ...f}))).slice(0, LIMIT_RUNS);
const myDatasets = new Set(mine.map((e) => e.dataset));
const myFinals = finals.filter((f) => myDatasets.has(f.dataset));
const viewerChecked = new Set();
const answerText = (value) => (value === null ? "—" : typeof value === "object" ? JSON.stringify(value) : String(value));
for (const run of myFinals) {
  problems = [];
  const ok = [];
  await openStudio({run: run.run_id, evaluator: true});
  const loaded = await waitFor(`state.runId === ${JSON.stringify(run.run_id)} && state.events.length > 0 && document.querySelector("#as-dataset").textContent.length > 0`, 30000);
  ok.push(check(`${run.run_id}: run discoverable and loaded`, loaded));
  await waitFor(`Boolean(state.reference?.state) && document.querySelector("#gt-cell").dataset.state === state.reference.state`, 30000);
  const view = await evaluate(`({dataset: document.querySelector("#as-dataset").textContent, final: document.querySelector("#final-value").textContent,
    gt: document.querySelector("#gt-cell").dataset.state, evalLabel: document.querySelector("#eval-label").textContent,
    evalHidden: document.querySelector("#eval-label").classList.contains("hidden"),
    thumbs: [...document.querySelectorAll("#dataset-images .gallery-thumb span")].map((n) => n.textContent),
    detail: document.querySelector("#dataset-images .gallery-detail figcaption")?.textContent || "",
    story: document.querySelectorAll("#story-list > li").length, parsec: document.querySelector("#parsec-view")?.textContent || "",
    search: document.querySelectorAll("#search-list .search-call").length, searchHidden: document.querySelector("#search-evidence").classList.contains("hidden"),
    label: document.querySelector("#est-cell .as-label").textContent})`);
  ok.push(check(`${run.run_id}: benchmark and example association`, view.dataset.includes(run.dataset) && view.dataset.includes(`Index ${run.sample}`), view.dataset));
  if (run.state === "COMPLETED") ok.push(check(`${run.run_id}: actual final answer rendered`, view.final === answerText(run.final), `${view.final.slice(0, 80)} vs ${answerText(run.final).slice(0, 80)}`));
  else ok.push(check(`${run.run_id}: failed/timed-out run shows no fabricated answer`, view.final === "—" || view.final === "Abstained", view.final));
  if (run.images > 1) ok.push(check(`${run.run_id}: ${run.images} images navigable in order`, view.thumbs.length === run.images
    && view.thumbs.every((t, i) => t === `Image ${i + 1}`), JSON.stringify(view.thumbs)));
  if (run.images >= 1) ok.push(check(`${run.run_id}: selected image detail shown`, view.detail.startsWith(`Image 1 of ${run.images}`), view.detail));
  ok.push(check(`${run.run_id}: search evidence matches recorded calls`, run.search ? view.search === run.search && !view.searchHidden : view.searchHidden, `${view.search} vs ${run.search}`));
  ok.push(check(`${run.run_id}: investigation story rendered`, view.story > 0 || run.state !== "COMPLETED"));
  ok.push(check(`${run.run_id}: PARSEC view rendered`, view.parsec.length > 0));
  const extra = await evaluate(`(() => {
    const ref = state.reference;
    const boxes = ref?.state === "AVAILABLE" && ref.provenance?.coordinate_frame === "normalized_xyxy_1000" && Array.isArray(ref.value) ? ref.value.length : null;
    return {referenceBoxes: boxes, drawn: document.querySelectorAll(".dataset-overlay.reference rect").length,
      aliasLinks: [...document.querySelectorAll("#search-list li")].filter((li) => /webpage_url_\d/.test(li.textContent)).length};
  })()`);
  if (extra.referenceBoxes !== null && run.images === 1) {
    ok.push(check(`${run.run_id}: authorized reference boxes drawn on the original image`, extra.drawn === Math.min(extra.referenceBoxes, 300), JSON.stringify(extra)));
  }
  if (run.search) ok.push(check(`${run.run_id}: webpage visits show fetched URLs, not aliases`, extra.aliasLinks === 0, JSON.stringify(extra)));
  if (run.state === "COMPLETED") {
    ok.push(check(`${run.run_id}: evaluator reference released after completion`, view.gt === "AVAILABLE", view.gt));
    if (run.published) ok.push(check(`${run.run_id}: official evaluation displayed`, !view.evalHidden && /Official|Evaluation/.test(view.evalLabel), view.evalLabel));
  }
  // Early replay never shows the final answer, reference values, or evaluation.
  await evaluate(`setReplayIndex(1); true`);
  await waitFor(`document.querySelector("#final-value").textContent === "—"`, 5000);
  const early = await evaluate(`({final: document.querySelector("#final-value").textContent, gt: document.querySelector("#gt-cell").dataset.state,
    overlays: document.querySelectorAll(".dataset-overlay.reference, .dataset-overlay.prediction").length,
    evalHidden: document.querySelector("#eval-label").classList.contains("hidden")})`);
  ok.push(check(`${run.run_id}: early replay seals answer and reference`, early.final === "—" && early.gt === "SEALED" && early.overlays === 0 && early.evalHidden, JSON.stringify(early)));
  await evaluate(`goLive(); true`);
  if (!viewerChecked.has(run.dataset) && run.state === "COMPLETED") {
    viewerChecked.add(run.dataset);
    await openStudio({run: run.run_id, evaluator: false});
    // Wait for the fetched reference status (the strip starts at its NOT_AVAILABLE default).
    await waitFor(`state.runId === ${JSON.stringify(run.run_id)} && state.events.length > 0 && Boolean(state.reference?.state)
      && document.querySelector("#gt-cell").dataset.state === state.reference.state`, 20000);
    const viewer = await evaluate(`({gt: document.querySelector("#gt-cell").dataset.state, value: document.querySelector("#gt-value").textContent,
      overlays: document.querySelectorAll(".dataset-overlay.reference").length})`);
    ok.push(check(`${run.run_id}: viewer cannot see the reference`, viewer.gt === "ACCESS_DENIED" && viewer.overlays === 0, JSON.stringify(viewer)));
  }
  ok.push(check(`${run.run_id}: no unexpected console errors`, problems.length === 0, problems.join(" | ")));
  runRecords.push({dataset: run.dataset, run_id: run.run_id, row_position: run.row, state: run.state, passed: ok.every(Boolean)});
}

// ---- C. rapid switching between benchmarks --------------------------------------------
const pick = (name) => finals.find((f) => f.dataset === name && f.state === "COMPLETED");
const sequence = ["FSC147_val", "MMSearchPlus", "MMSIBench_wo_circular", "FSCD_LVIS_bbox_val", "RealWorldQA"].map(pick).filter(Boolean);
if (PRIMARY && sequence.length >= 3) {
  await openStudio({evaluator: true});
  await evaluate(`(() => { for (const id of ${JSON.stringify(sequence.map((r) => r.run_id))}) { state.pendingRun = null; loadRun(id); } return true; })()`);
  const last = sequence.at(-1);
  await waitFor(`state.runId === ${JSON.stringify(last.run_id)} && state.events.length > 0`, 20000);
  await sleep(2500);
  const rapid = await evaluate(`({run: state.runId, dataset: document.querySelector("#as-dataset").textContent, final: document.querySelector("#final-value").textContent,
    snapshot: state.snapshot?.run_id || state.snapshot?.manifest?.run_id || null, alt: document.querySelector("#dataset-images .gallery-detail img")?.alt || ""})`);
  check("rapid run switching keeps only the last selection", rapid.run === last.run_id && rapid.dataset.includes(last.dataset)
    && rapid.final === answerText(last.final), JSON.stringify(rapid));
  // Rapid explorer switching: the last benchmark wins.
  await evaluate(`(() => { for (const d of ["FSC147_val", "MMSearchPlus", "MMSIBench_wo_circular", "FSCD_LVIS_bbox_val", "RealWorldQA"]) window.StudioBenchmarks.selectBenchmark(d); return true; })()`);
  await waitFor(`document.querySelector("#bench-meta h3")?.textContent.startsWith("RealWorldQA") && document.querySelectorAll("#bench-examples tbody tr").length > 0`, 15000);
  await sleep(1500);
  const meta = await evaluate(`({title: document.querySelector("#bench-meta h3").textContent, rows: document.querySelectorAll("#bench-examples tbody tr").length,
    selected: window.StudioBenchmarks.state.dataset})`);
  check("rapid explorer switching keeps the last benchmark", meta.title.startsWith("RealWorldQA") && meta.selected === "RealWorldQA"
    && meta.rows === expectations.find((e) => e.dataset === "RealWorldQA").selection.examples.length, JSON.stringify(meta));
}

// ---- D. representative screenshots ---------------------------------------------------
async function runShot(name, dataset, selector, {evaluator = true, theme = "light", replay = null, predicate = null} = {}) {
  if (!datasets.includes(dataset)) { screenshots.push({name, skipped: `${dataset} is not part of suite ${manifest.suite_id}`}); return; }
  const candidates = finals.filter((f) => f.dataset === dataset && f.state === "COMPLETED" && (!predicate || predicate(f)));
  const run = candidates[0];
  if (!run) { check(`screenshot ${name}: a completed ${dataset} run exists`, false); return; }
  await openStudio({run: run.run_id, evaluator, theme});
  await waitFor(`state.runId === ${JSON.stringify(run.run_id)} && state.events.length > 0`, 20000);
  await waitFor(`document.querySelector("#gt-cell").dataset.state !== "LOADING"`, 10000);
  if (replay !== null) await evaluate(`setReplayIndex(${replay}); true`);
  await shot(name, selector);
}
if (PRIMARY) {
await runShot("03-counting-investigation", "FSC147_val", "main");
await runShot("04-single-category-detection", "FSCD_147_bbox_val", "#dataset-evidence");
await runShot("05-dense-fscd-lvis-detection", "FSCD_LVIS_bbox_val", "#dataset-evidence");
await runShot("06-multi-category-odinw", "ODinW13_bbox_val_qwen3", "#dataset-evidence");
await runShot("07-visual-search-sources", "MMSearch", "#search-evidence", {predicate: (f) => f.search > 0});
await runShot("08-multi-image-mmsearch-plus", "MMSearchPlus", "#dataset-evidence", {predicate: (f) => f.images > 1});
await runShot("09-multiple-choice-vqa", "RealWorldQA", "#answer-strip");
await runShot("10-yes-no-hallucination", "HallusionBench", "#answer-strip");
await runShot("11-free-form-vqa", "SimpleVQA", "#answer-strip");
await runShot("12-multi-image-spatial", "MMSIBench_wo_circular", "#dataset-evidence");
const depthRun = finals.find((f) => f.state === "COMPLETED" && /Depth_Estimation_Tool|Camera_Trajectory_Tool/.test(
  existsSync(join(SUITE, "runs", f.run_id, "events.jsonl")) ? readFileSync(join(SUITE, "runs", f.run_id, "events.jsonl"), "utf8") : ""));
if (depthRun) await runShot("13-depth-or-camera-evidence", depthRun.dataset, "#dataset-evidence", {predicate: (f) => f.run_id === depthRun.run_id});
else check("13-depth-or-camera-evidence: no real run invoked depth or camera trajectory (not fabricated)", true);
await runShot("14-parsec-gantt-timeline", "FSCD_147_bbox_val", "#parsec-panel");
const planRun = finals.find((f) => f.state === "COMPLETED" && /PLAN_EXECUTION_COMPLETED/.test(
  existsSync(join(SUITE, "runs", f.run_id, "events.jsonl")) ? readFileSync(join(SUITE, "runs", f.run_id, "events.jsonl"), "utf8") : ""));
if (planRun) await runShot("15-plan-dag", planRun.dataset, "#parsec-panel", {predicate: (f) => f.run_id === planRun.run_id});
else check("15-plan-dag: no model-declared plan was executed in real runs (none fabricated)", true);
await runShot("16-benchmark-specific-evaluation", "CountQA", "#answer-strip");
await runShot("17-reference-sealed-before-completion", "RealWorldQA", "#answer-strip", {replay: 1});
await runShot("18-authorized-reference-after-completion", "FSCD_147_bbox_val", "#answer-strip");
await runShot("19-light-theme", "MMSIBench_wo_circular", null, {theme: "light"});
await runShot("20-dark-theme", "MMSIBench_wo_circular", null, {theme: "dark"});
// Phone-width layout: explorer and gallery must not overflow horizontally.
await send("Emulation.setDeviceMetricsOverride", {width: 390, height: 844, deviceScaleFactor: 1, mobile: true});
await openStudio({evaluator: false});
await waitFor(`document.querySelectorAll(".bench-card").length > 0`, 20000);
const overflow = await evaluate(`document.documentElement.scrollWidth - document.documentElement.clientWidth`);
check("phone width: no horizontal page scroll in explorer", overflow <= 1, String(overflow));
await shot("21-phone-explorer", null);
}

const report = {
  suite_id: manifest.suite_id, generated_at: new Date().toISOString(),
  benchmarks_checked: datasets.length, examples_checked: exampleRecords.length,
  examples_passed: exampleRecords.filter((r) => r.passed).length, runs_checked: runRecords.length,
  runs_passed: runRecords.filter((r) => r.passed).length, browser_checks: checks.length,
  browser_checks_passed: checks.filter((c) => c.ok).length, failures: checks.filter((c) => !c.ok),
  examples: exampleRecords, runs: runRecords, screenshots,
  evidence_label: "REAL: every run is a recorded Qwen3-VL-8B investigation; no fixtures are used here",
};
if (SHARDS > 1) Object.assign(report, {shard: SHARD, shards: SHARDS, checks});
writeFileSync(join(OUT, SHARDS > 1 ? `browser-benchmark-report.shard${SHARD}.json` : "browser-benchmark-report.json"), JSON.stringify(report, null, 2));
console.log(`${SHARDS > 1 ? `shard ${SHARD}/${SHARDS}: ` : ""}${report.browser_checks_passed}/${report.browser_checks} checks · examples ${report.examples_passed}/${report.examples_checked} · runs ${report.runs_passed}/${report.runs_checked}`);
socket.close(); chrome.kill("SIGTERM");
process.exit(report.failures.length ? 1 : 0);
