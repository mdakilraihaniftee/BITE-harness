"use strict";

(function (root) {
  const number = (value) => {
    if (typeof value === "number") return Number.isFinite(value) ? value : null;
    if (typeof value !== "string" || !/^[-+]?\d+(?:\.\d+)?(?:\/\d+)?$/.test(value)) return null;
    const [whole, divisor = 1] = value.split("/");
    const result = Number(whole) / Number(divisor);
    return Number.isFinite(result) ? result : null;
  };
  const first = (...values) => values.map(number).find((value) => value !== null) ?? null;
  const getStart = (task) => first(task.credit_committed_s, task.start);
  const getFinish = (task) => first(task.artifact_ready_s, task.finish);
  const getRelease = (task) => first(task.observable_s, task.observable_at);
  const getDecisionTime = (decision) => first(decision.decision_finished_s, decision.t);
  const getCharge = (task) => number(task.charge);

  function steps(record) {
    const entries = [];
    const add = (time, kind, title, detail, action) => {
      if (time !== null) entries.push({time, kind, title, detail, action, sequence: entries.length});
    };
    (record.decisions || []).forEach((decision) => {
      const time = getDecisionTime(decision);
      add(time, "scheduler", "Scheduling decision", decision);
      for (const receipt of decision.elastic?.receipts || []) {
        add(time, "verification", `${receipt.kind} · accepted`, receipt);
      }
      for (const rejection of decision.elastic?.rejections || []) {
        add(time, "verification", `${rejection.kind} · rejected`, rejection);
      }
    });
    for (const task of record.timeline || []) {
      const start = getStart(task), finish = getFinish(task), release = getRelease(task);
      add(start, "commit", task.speculative ? "Speculative commitment" : "Acquisition commitment", task, task.action);
      add(finish, "tool", task.ok === false ? "Tool attempt failed" : "Tool artifact ready", task, task.action);
      add(release, "evidence", task.probe ? "Observation available" : "Artifact observable", task, task.action);
    }
    const events = new Map();
    const recorded = [...(record.outcome?.scheduling?.elastic?.events || []),
      ...(record.decisions || []).flatMap((decision) => decision.elastic?.events || [])];
    const origin = first(...(record.decisions || []).map((d) => d.planning?.physical_timing?.protected_origin_s));
    for (const event of recorded) {
      const key = JSON.stringify(event);
      if (events.has(key)) continue;
      events.set(key, event);
      const relative = number(event.t_rel);
      const time = first(event.t, event.time_s, relative !== null && origin !== null ? origin + relative : null);
      add(time, "verification", event.event || "Elastic event", event, event.action);
    }
    const outcome = record.outcome || {};
    add(first(outcome.timing?.evidence_ready_s, outcome.evidence_ready_s), "endpoint", "Required evidence ready", {});
    add(first(outcome.timing_answer?.answer_ready_s), "endpoint", "Final answer ready", {});
    const sameTimeOrder = {tool: 0, evidence: 1, scheduler: 2, verification: 3, commit: 4, endpoint: 5};
    return entries.sort((a, b) => a.time - b.time || sameTimeOrder[a.kind] - sameTimeOrder[b.kind] || a.sequence - b.sequence);
  }

  function frame(record, time = Infinity) {
    const outcome = record.outcome || {};
    const decisions = (record.decisions || []).filter((d) => {
      const t = getDecisionTime(d);
      return t !== null && t <= time;
    });
    const decision = decisions.at(-1) || {};
    const attempts = (record.timeline || []).filter((task) => {
      const start = getStart(task);
      return start !== null && start <= time;
    });
    const observations = Object.assign({}, ...decisions.map((d) => d.observations || {}),
      time === Infinity ? outcome.measured_outcomes || {} : {});
    for (const [probe, value] of Object.entries(outcome.measured_outcomes || {})) {
      const sources = (record.timeline || []).filter((task) => task.action === probe && task.probe);
      const release = sources.length === 1 ? getRelease(sources[0]) : null;
      if (!(probe in observations) && release !== null && release <= time) observations[probe] = value;
    }
    const active = attempts.filter((task) => {
      const release = first(task.resource_released_s, task.observable_at);
      const start = getStart(task);
      return start <= time && (release === null ? false : time < release);
    });
    const occupancy = {};
    for (const task of active) if (task.pool) occupancy[task.pool] = (occupancy[task.pool] || 0) + 1;
    const budget = number(outcome.budget);
    const recorded = first(decision.elastic?.history?.committed, decision.committed);
    // Use individual irreversible charges for the replay ledger. A recorded summary supplies
    // the total when an archive lacks a complete dispatch timeline.
    const tally = (record.timeline || []).length && attempts.every((task) => getCharge(task) !== null)
      ? attempts.reduce((total, task) => total + getCharge(task), 0) : null;
    const committed = time === Infinity ? first(outcome.committed, tally, recorded)
      : first(tally, recorded);
    const reserved = first(decision.reservation_after_dispatch, decision.reservation, decision.required_future_reservation);
    const unspent = committed !== null && budget !== null ? budget - committed : null;
    const decisionCommitted = first(decision.committed, decision.elastic?.history?.committed);
    const after = number(decision.reservation_after_dispatch);
    const due = number(decision.charge_due);
    const reservedAt = decisionCommitted !== null && after !== null && due !== null
      ? decisionCommitted + due : decisionCommitted;
    return {time, decision, decisions, attempts, observations, occupancy, committed, reserved, unspent,
      unreserved: budget !== null && reserved !== null && reservedAt !== null ? budget - reservedAt - reserved : null,
      receipts: decisions.flatMap((d) => d.elastic?.receipts || []),
      rejections: decisions.flatMap((d) => d.elastic?.rejections || [])};
  }

  function actions(record) {
    if (record.plan?.actions?.length) return record.plan.actions;
    const declared = record.plan?.branches?.flatMap((branch) => branch.actions || []) || [];
    const seen = new Map();
    for (const action of declared) if (action.id) seen.set(action.id, action);
    for (const task of record.timeline || []) {
      if (seen.has(task.action)) seen.set(task.action, {...task, ...seen.get(task.action), id: task.action});
      else seen.set(task.action, {...task, id: task.action});
    }
    return [...seen.values()];
  }

  function actionState(action, snap, outcome = {}) {
    const guard = action.guards || [];
    const known = ([probe]) => Object.hasOwn(snap.observations, probe);
    const contradicted = guard.some(([probe, value]) => known([probe]) && snap.observations[probe] !== value);
    const unresolved = guard.some((test) => !known(test));
    const attempts = snap.attempts.filter((task) => task.action === action.id);
    const latest = attempts.at(-1);
    const finish = latest && getFinish(latest);
    const observable = latest && getRelease(latest);
    const terminal = snap.time === Infinity;
    if (terminal && outcome.attribution?.unnecessary_actions?.includes(action.id)
      && outcome.attribution?.realized_outcome_known && latest) return "Unnecessary · charged";
    if (latest) {
      if (finish === null || finish > snap.time) return terminal ? "Committed · completion unavailable" : "Running";
      if (latest.ok === false) return "Attempt failed";
      if (terminal && outcome.legal_evidence?.includes(action.id)) return "Legally adopted";
      if (observable !== null && observable > snap.time) return "Artifact ready · awaiting release";
      return unresolved ? "Artifact ready · guard unresolved" : "Artifact available";
    }
    if (contradicted) return "Guard ruled out · uncommitted";
    if (terminal && outcome.attribution?.budget_refused_actions?.includes(action.id)) return "Budget refused · uncharged";
    if (unresolved) return action.speculative_ok ? "May speculate · guard unresolved" : "Guard blocks dispatch";
    if ((action.depends_on || []).some((id) => !snap.attempts.some((task) => task.action === id
      && getRelease(task) !== null && getRelease(task) <= snap.time))) return "Awaiting prerequisite";
    if (snap.decision.available?.includes(action.id) && !snap.decision.dispatched?.includes(action.id)) {
      if (snap.decision.available_resources?.pools?.[action.pool] === 0) return "Awaiting resource";
      return "Ready · deferred";
    }
    return terminal ? "Uncommitted" : "Pending";
  }

  function schedule(record, snap, scenario) {
    const plan = record.outcome?.scheduling || {};
    const rootSchedule = snap.time === Infinity || snap.decisions.length
      ? record.outcome?.root_schedule || plan.initial_witness || record.outcome?.initial_witness : null;
    const rootRows = rootSchedule?.rows || rootSchedule?.starts;
    const accepted = snap.receipts.at(-1);
    const recovering = snap.decision.timed_mode === "PROTECTED_RECOVERY";
    const find = (rows) => {
      if (!Array.isArray(rows)) return null;
      const entry = rows.find((row) => Array.isArray(row) && row.length === 2 && row[0] === scenario && Array.isArray(row[1]));
      return entry?.[1] || null;
    };
    return {rootSchedule, root: find(rootRows), accepted, recovering,
      continuation: recovering ? null : find(accepted?.rows)};
  }

  // B9 receipt columns are in capacity-model order (probes first and stable
  // depth-first physical prerequisites), independent of resource lane order.
  function scheduleActions(record) {
    const list = actions(record);
    const byId = new Map(list.map((action) => [action.id, action]));
    const seen = new Set();
    const ordered = [];
    function visit(id) {
      if (seen.has(id) || !byId.has(id)) return;
      seen.add(id);
      const action = byId.get(id);
      (action.depends_on || []).forEach(visit);
      ordered.push(action);
    }
    for (const action of list.filter((item) => item.probe)) visit(action.id);
    for (const action of list) visit(action.id);
    return ordered;
  }

  const value = {number, first, getStart, getFinish, getRelease, getDecisionTime, steps, frame, actions,
    actionState, schedule, scheduleActions};
  if (typeof module === "object") module.exports = value;
  else root.StudioCampaignState = value;
})(globalThis);
