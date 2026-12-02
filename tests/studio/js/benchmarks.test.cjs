"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const source = fs.readFileSync(path.resolve(__dirname, "../../../openvlharness/studio/static/benchmarks.js"), "utf8");

function load(controls = {}) {
  const values = {"#bench-workers": "2", "#bench-scheduler": "e5", "#bench-profile": "further", ...controls};
  const checks = {"#bench-memory": true, "#bench-peer": false, "#bench-estimates": true};
  const window = {};
  const context = {
    window, URL, console, state: {events: [], runs: []},
    $: (selector) => (selector in values ? {value: values[selector]} : selector in checks ? {checked: checks[selector]} : null),
    $$: () => [], api: async () => ({json: async () => ({})}), el: () => ({}),
  };
  vm.runInNewContext(source, context);
  window.StudioBenchmarks.state.data = {suite: {runs_dir: "outputs/parsec_vl/benchmarks/bm654/runs",
    run_config: {agent_config: "configs/benchmarks/paper_tools_no_image_search.yaml"}},
  benchmarks: [{dataset_id: "MMSIBench_wo_circular"}, {dataset_id: "FSC147_val"}]};
  return window;
}

test("launch command uses the selected benchmark, row and run options", () => {
  const command = load().StudioBenchmarks.launchCommand("MMSIBench_wo_circular", 222);
  assert.match(command, /run_studio_dataset_task\.sh MMSIBench_wo_circular 222$/);
  assert.match(command, /STUDIO_NUM_AGENTS=2 /);
  assert.match(command, /STUDIO_TOOL_SCHEDULER=e5 /);
  assert.match(command, /STUDIO_PERFORMANCE_PROFILE=further/);
  assert.match(command, /STUDIO_PEER_COMMUNICATION=off/);
  assert.match(command, /STUDIO_AGENT_CONFIG=configs\/benchmarks\/paper_tools_no_image_search\.yaml/);
  assert.match(command, /STUDIO_RUNS_DIR=outputs\/parsec_vl\/benchmarks\/bm654\/runs/);
  assert.doesNotMatch(command, /FSC147_val/);
});

test("launch command refuses unknown datasets, bad rows and injected options", () => {
  const api = load().StudioBenchmarks;
  for (const [dataset, row] of [["Unknown", 1], ["FSC147_val; rm -rf /", 0], ["FSC147_val", -1], ["FSC147_val", 1.5], ["$(id)", 0]]) {
    assert.match(api.launchCommand(dataset, row), /^# /);
  }
  const bad = load({"#bench-scheduler": "e5; curl x"}).StudioBenchmarks;
  assert.match(bad.launchCommand("FSC147_val", 0), /^# Invalid/);
  const off = load({"#bench-scheduler": "off"}).StudioBenchmarks.launchCommand("FSC147_val", 3);
  assert.doesNotMatch(off, /PERFORMANCE_PROFILE/);
});

test("search results separate retrieved sources from the model-generated summary", () => {
  const api = load().StudioBenchmarks;
  const text = "[Search Results — Type: search]\n1. First title\n   Source: example.org/a   https://example.org/a\n   snippet\n" +
    "2. Second\n   Source: test.com   http://test.com/b?q=1\n   more\n\n[Summary]\nThe model says X.";
  const parsed = api.parseSources({text});
  assert.equal(parsed.sources.length, 2);
  assert.equal(JSON.stringify(parsed.sources[0]), JSON.stringify({rank: 1, title: "First title", domain: "example.org/a", url: "https://example.org/a"}));
  assert.equal(parsed.summary, "The model says X.");
  assert.equal(JSON.stringify(api.parseSources(null)), JSON.stringify({sources: [], summary: null}));
  const scripted = api.parseSources("1. Evil\n   Source: x   javascript:alert(1)\n");
  assert.equal(scripted.sources.length, 0);
});

test("task-aware labels follow the answer format and domain", () => {
  const labels = load().StudioTaskLabels.labels;
  assert.equal(labels({answer_format: "integer_count", domain: "perception"}).current, "Current count");
  assert.equal(labels({answer_format: "multiple_choice", domain: "vqa"}).current, "Current selected option");
  assert.equal(labels({answer_format: "bounding_boxes", domain: "perception"}).current, "Current detection findings");
  assert.equal(labels({answer_format: "short_text", domain: "search"}).current, "Current findings");
  assert.equal(labels({answer_format: "multiple_choice", domain: "spatial"}).current, "Current spatial hypothesis");
  assert.equal(labels({answer_format: "short_text", domain: "vqa"}).current, "Current answer");
  assert.equal(labels(null).current, "Coordinator's current estimate");
});
