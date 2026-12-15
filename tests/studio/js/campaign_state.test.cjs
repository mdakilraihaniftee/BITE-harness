const {test} = require("node:test");
const assert = require("node:assert/strict");
const C = require("../../../openvlharness/studio/static/campaign-state.js");

const record = {
  plan: {actions: [
    {id: "probe", probe: true, depends_on: []},
    {id: "backup", guards: [["probe", "miss"]], speculative_ok: true},
    {id: "dependent", depends_on: ["probe"], guards: [["probe", "hit"]]},
  ]},
  outcome: {budget: 6, committed: 5, measured_outcomes: {probe: "hit"}, legal_evidence: ["probe", "dependent"],
    attribution: {realized_outcome_known: true, unnecessary_actions: ["backup"]},
    root_schedule: {identity: "root", rows: [[0, ["0", null, "2"]]]}},
  decisions: [
    {t: 0, committed: 0, charge_due: 3, reservation_after_dispatch: 2, support: [0, 1], observations: {},
      elastic: {receipts: [{kind: "RECERTIFIED", rows: [[0, ["0", null, "2"]]]}]}},
    {t: 2, committed: 3, charge_due: 2, reservation_after_dispatch: 0, support: [0], observations: {probe: "hit"},
      elastic: {receipts: [{kind: "TRANSLATE", rows: [[0, ["0", null, "2"]]]}],
        rejections: [{kind: "ADVANCE", reason: "INFORMATION_PROTECTION", rows: [[0, ["0", null, "1"]]]}]}},
  ],
  timeline: [
    {action: "probe", credit_committed_s: 0, artifact_ready_s: 1.9, observable_s: 2, resource_released_s: 2,
      pool: "gpu", charge: 2, probe: true, ok: true},
    {action: "backup", credit_committed_s: 0.1, artifact_ready_s: 1.1, observable_s: 1.1, resource_released_s: 1.1,
      pool: "gpu", charge: 1, speculative: true, ok: true},
    {action: "dependent", credit_committed_s: 2, artifact_ready_s: 3, observable_s: 3.1, resource_released_s: 3.1,
      pool: "cpu", charge: 2, ok: true},
  ],
};

test("replay preserves simultaneous resource use and irreversible commitments", () => {
  const early = C.frame(record, 0.5);
  assert.deepEqual(early.occupancy, {gpu: 2});
  assert.equal(early.committed, 3);
  assert.equal(early.reserved, 2);
  assert.equal(early.unreserved, 1);
  assert.equal(C.actionState(record.plan.actions[1], early, record.outcome), "Running");
  assert.equal(C.actionState(record.plan.actions[0], C.frame(record, 1.99)), "Artifact ready · awaiting release");
  const end = C.frame(record);
  assert.equal(C.actionState(record.plan.actions[1], end, record.outcome), "Unnecessary · charged");
  assert.equal(end.committed, 5);
  assert.equal(end.unspent, 1);
  assert.deepEqual(end.occupancy, {});
});

test("observations precede same-time dispatch and rejected rows never become current", () => {
  const at = C.steps(record).filter((item) => item.time === 2);
  assert.equal(at[0].title, "Observation available");
  assert.equal(at.at(-1).kind, "commit");
  const end = C.frame(record);
  assert.equal(C.schedule(record, end, 0).accepted.kind, "TRANSLATE");
  assert.deepEqual(C.schedule(record, C.frame(record, 0.2), 0).root, ["0", null, "2"]);
  assert.equal(end.rejections[0].reason, "INFORMATION_PROTECTION");
});

test("guard legality and missing values stay distinct from speculative permission", () => {
  const initial = C.frame(record, -1);
  assert.equal(C.actionState(record.plan.actions[1], initial), "May speculate · guard unresolved");
  assert.equal(C.actionState(record.plan.actions[2], initial), "Guard blocks dispatch");
  const empty = C.frame({outcome: {budget: 7}, timeline: []});
  assert.equal(empty.committed, null);
  assert.equal(empty.unspent, null);
  assert.equal(C.number("5/4"), 1.25);
  assert.equal(C.number("Infinity"), null);
});

test("receipt columns use probe-first physical dependency order", () => {
  const plan = {actions: [{id: "independent"}, {id: "probe", probe: true, depends_on: ["pre"]}, {id: "pre"}]};
  assert.deepEqual(C.scheduleActions({plan}).map((action) => action.id), ["pre", "probe", "independent"]);
});
