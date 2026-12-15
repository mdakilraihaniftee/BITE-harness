"use strict";

(function () {
  const M = window.StudioCampaignState;
  const NS = "http://www.w3.org/2000/svg";
  const pageSize = 24;
  const id = (name) => document.getElementById(`bc-${name}`);
  const val = (x) => x === null || x === undefined || x === "" ? "Unavailable" : typeof x === "boolean" ? (x ? "Yes" : "No") : String(x);
  const seconds = (x) => M.number(x) === null ? "Unavailable" : `${M.number(x).toFixed(4).replace(/0+$/, "").replace(/\.$/, "")} s`;
  const label = (x) => String(x || "").replaceAll("_", " ");
  const hosted = (path) => api(path, {evaluator: true}).then((response) => response.json());
  const endpoint = (key) => `/api/campaign/records/${encodeURIComponent(key)}`;
  const wait = (ms) => new Promise((resolve) => window.setTimeout(resolve, ms));
  const elapsed = (event, start) => event.timestamp && Number.isFinite(start)
    ? Math.max(0, (Date.parse(event.timestamp) - start) / 1000) : null;
  const mode = new URL(location.href).searchParams.get("studio") === "campaign";

  const view = {
    offset: 0, catalog: 0, selection: 0, record: null, episode: null, at: Infinity, events: [], currentEvent: null,
    action: "", tab: "schedule", zoom: 1, scenario: 0, play: 0, from: 0, matches: null, against: [], objectUrls: new Map(),
    eventPage: 0, agent: "", agentPosition: Infinity, liveKey: "", liveRun: "", liveEpisode: 0,
  };

  function html(tag, value, className) {
    return el(tag, className || "", value);
  }

  function button(text, callback, className = "quiet") {
    const node = html("button", text, className);
    node.type = "button";
    node.addEventListener("click", callback);
    return node;
  }

  function select(host, options, wanted) {
    host.replaceChildren();
    for (const [value, name, disabled] of options) {
      const item = html("option", name);
      item.value = value;
      item.disabled = Boolean(disabled);
      host.append(item);
    }
    if (options.some(([value, , disabled]) => !disabled && value === wanted)) host.value = wanted;
  }

  function heading(host, title, description) {
    const div = html("div", null, "bc-section-heading");
    div.append(html("h3", title));
    if (description) div.append(html("p", description, "muted"));
    host.append(div);
    return div;
  }

  function facts(entries) {
    const dl = html("dl", null, "bc-facts");
    for (const [key, value] of entries) dl.append(html("dt", key), html("dd", val(value)));
    return dl;
  }

  function raw(title, value) {
    const details = html("details", null, "bc-raw");
    details.append(html("summary", title), html("pre", JSON.stringify(value, null, 2)));
    return details;
  }

  function svg(tag, attributes = {}, value) {
    const node = document.createElementNS(NS, tag);
    for (const [name, item] of Object.entries(attributes)) node.setAttribute(name, item);
    if (value !== undefined) node.textContent = value;
    return node;
  }

  function graphic(width, height, title) {
    const node = svg("svg", {viewBox: `0 0 ${width} ${height}`, width, height, role: "img", "aria-label": title});
    node.append(svg("title", {}, title), svg("rect", {width, height, fill: "#fff"}));
    return node;
  }

  function graphicText(x, y, value, props = {}) {
    return svg("text", {x, y, fill: "#263349", "font-family": "system-ui, sans-serif", "font-size": 12, ...props}, value);
  }

  function wallTitle(node, text) {
    node.append(svg("title", {}, text));
    return node;
  }

  function svgButton(node, callback, accessible) {
    node.setAttribute("role", "button");
    node.setAttribute("tabindex", "0");
    node.setAttribute("aria-label", accessible);
    node.addEventListener("click", callback);
    node.addEventListener("keydown", (event) => {
      if (event.key === " " || event.key === "Enter") { event.preventDefault(); callback(); }
    });
  }

  function scrollGraphic(node) {
    const div = html("div", null, "bc-svg-scroll");
    div.append(node);
    return div;
  }

  function save(name, content, type) {
    const object = URL.createObjectURL(new Blob([content], {type}));
    const link = html("a");
    link.href = object; link.download = name;
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(object), 30000);
  }

  function saveGraphic(name, node, record) {
    const clone = node.cloneNode(true);
    clone.prepend(svg("desc", {}, JSON.stringify({record: record.record, provenance: record.provenance})));
    save(`${name}.svg`, new XMLSerializer().serializeToString(clone), "image/svg+xml");
  }

  function palette(action, status) {
    if (/failed|refused/.test(status)) return ["#fce4e1", "#a52c39"];
    if (/adopted/.test(status)) return ["#dff4e9", "#187456"];
    if (/ruled out|uncommitted/.test(status)) return ["#eef0f3", "#606d7d"];
    if (action.speculative_ok) return ["#fff0d8", "#97520d"];
    return ["#e5effb", "#265c9f"];
  }

  function planDiagram(actions, snap, record, onSelect, selected) {
    const physical = new Map(actions.map((action) => [action.id, action.depends_on || []]));
    const depths = new Map();
    function depth(action, visiting = new Set()) {
      if (depths.has(action)) return depths.get(action);
      if (visiting.has(action)) return 0;
      const path = new Set([...visiting, action]);
      const parents = (physical.get(action) || []).filter((parent) => physical.has(parent));
      const next = parents.length ? 1 + Math.max(...parents.map((parent) => depth(parent, path))) : 0;
      depths.set(action, next);
      return next;
    }
    const cols = new Map(), points = new Map();
    for (const action of actions) {
      const column = depth(action.id);
      const row = cols.get(column) || 0;
      cols.set(column, row + 1);
      points.set(action.id, {x: 21 + column * 247, y: 50 + row * 100});
    }
    const width = 255 + Math.max(0, ...depths.values()) * 247;
    const height = 88 + Math.max(1, ...cols.values()) * 100;
    const plan = graphic(width, height, "Conditional investigation plan");
    plan.append(graphicText(18, 25, "Solid · physical prerequisite    Dashed · observation guard", {"font-size": 11}));
    const marker = svg("marker", {id: "bc-arrow", viewBox: "0 0 10 10", refX: 9, refY: 5,
      markerWidth: 5, markerHeight: 5, orient: "auto-start-reverse"});
    marker.append(svg("path", {d: "M 0 0 L 10 5 L 0 10 Z", fill: "#4b647f"}));
    const defs = svg("defs"); defs.append(marker); plan.append(defs);
    for (const action of actions) {
      const target = points.get(action.id);
      const edges = [...(action.depends_on || []).map((parent) => [parent, null]),
        ...(action.guards || []).map(([probe, outcome]) => [probe, outcome])];
      for (const [from, guard] of edges) {
        const start = points.get(from);
        if (!start || from === action.id) continue;
        const sx = start.x + 211, sy = start.y + (guard === null ? 27 : 48);
        const tx = target.x, ty = target.y + (guard === null ? 27 : 48);
        const sameColumn = sx > tx;
        const path = sameColumn
          ? `M ${sx} ${sy} h 15 V ${ty - 62} H ${tx - 10} V ${ty} H ${tx}`
          : `M ${sx} ${sy} C ${sx + 18} ${sy}, ${tx - 18} ${ty}, ${tx} ${ty}`;
        plan.append(wallTitle(svg("path", {d: path, fill: "none", stroke: guard === null ? "#4b647f" : "#9b5b14",
          "stroke-width": 1.7, "stroke-dasharray": guard === null ? "none" : "4 3", "marker-end": "url(#bc-arrow)"}),
        guard === null ? `${from} physically precedes ${action.id}` : `${from} = ${guard} guards ${action.id}`));
      }
    }
    for (const action of actions) {
      const {x, y} = points.get(action.id);
      const status = M.actionState(action, snap, record.outcome);
      const [fill, stroke] = palette(action, status);
      const type = action.probe ? "Observation backbone" : action.guards?.length
        ? (action.speculative_ok ? "Speculation authorized" : "Guard required")
        : action.depends_on?.length ? "Mandatory" : "Mandatory · independent";
      const node = svg("g", {class: "bc-plan-action", "data-action": action.id});
      node.append(svg("rect", {x, y, width: 211, height: 78, rx: 7, fill, stroke, "stroke-width": action.id === selected ? 3 : 1.3}),
        graphicText(x + 9, y + 17, `${action.id} · ${String(action.tool || "action").replace(/_Tool$/, "").replaceAll("_", " ")}`, {"font-weight": 700}),
        graphicText(x + 9, y + 35, type, {"font-size": 11}),
        graphicText(x + 9, y + 51, status, {fill: stroke, "font-size": 10}),
        graphicText(x + 9, y + 66, action.probe && Object.hasOwn(snap.observations, action.id)
          ? `Observed ${snap.observations[action.id]}`
          : (action.guards || []).map(([probe, value]) => `${probe} = ${value}`).join(", ").slice(0, 35), {"font-size": 10}));
      if (onSelect) svgButton(node, () => onSelect(action.id), `Inspect ${action.id} ${type} ${status}`);
      plan.append(node);
    }
    return plan;
  }

  function limit(record) {
    const outcome = record.outcome || {};
    return Math.max(0.1, ...M.steps(record).map((step) => step.time),
      M.number(outcome.deadline_s) || 0, M.number(outcome.timing?.drain_s) || 0);
  }

  function gantt(record, snap, {scale = limit(record), zoom = 1, scenario = 0, selectAction = null, selected = "", from = 0, to = scale} = {}) {
    const all = M.actions(record);
    const actionOrder = M.scheduleActions(record).map((action) => action.id);
    const schedule = M.schedule(record, snap, scenario);
    const width = Math.round(900 * zoom), left = 190, right = width - 26;
    const end = Math.max(from + 0.001, to);
    const x = (time) => left + Math.max(0, Math.min(1, (time - from) / (end - from))) * (right - left);
    const list = [...all].sort((a, b) => (a.pool || "").localeCompare(b.pool || ""));
    const pools = new Map();
    for (const item of list) {
      const pool = item.pool || "Pool unavailable";
      if (!pools.has(pool)) pools.set(pool, []);
      pools.get(pool).push(item);
    }
    const height = 112 + pools.size * 26 + list.length * 41;
    const diagram = graphic(width, height, `${record.record?.method_name || "Investigation"} scheduling timeline`);
    const outcome = record.outcome || {};
    const attempted = snap.attempts || [];
    const modeled = record.execution === "modeled" || record.execution === "shadow";
    const startDate = M.first(...(record.decisions || []).map((d) => d.planning?.physical_timing?.protected_origin_s),
      record.execution === "modeled" ? 0 : null);
    const elapsedTime = snap.time === Infinity ? limit(record) : snap.time;
    diagram.append(graphicText(17, 21, `${record.record?.method_name || "Scheduling"} · ${modeled ? "Modeled clock" : "Investigation clock"}`, {"font-size": 15, "font-weight": 700}),
      graphicText(17, 42, "Bar · commitment to artifact   ◆ observation / release   ▽ evidence ready   ╎ deadline", {"font-size": 11}),
      graphicText(17, 57, "Outline · modeled duration from accepted start   Gray marker · root if recorded", {"font-size": 11}));
    const ticks = 6 * zoom;
    for (let i = 0; i <= ticks; i += 1) {
      const value = from + (end - from) * i / ticks;
      const gx = x(value);
      diagram.append(svg("line", {x1: gx, y1: 76, x2: gx, y2: height - 19, stroke: "#e0e6ed"}),
        graphicText(gx, height - 6, `${value.toFixed(end < 3 ? 2 : 1)}`, {"text-anchor": "middle", "font-size": 10}));
    }
    diagram.append(graphicText(18, height - 6, "Seconds since investigation start", {"font-size": 10}));
    let y = 75;
    const durations = record.decisions?.find((decision) => decision.planning?.durations_s)?.planning.durations_s
      || outcome.timing?.duration_profile_context?.conservative_s || record.duration_context?.conservative_s || {};
    for (const [pool, entries] of pools) {
      const capacity = outcome.resources?.capacities?.[pool];
      diagram.append(svg("rect", {x: 16, y, width: width - 32, height: 21, rx: 4, fill: "#edf1f6"}),
        graphicText(22, y + 14, `${pool}${capacity === undefined ? "" : ` · capacity ${capacity}`}`, {"font-size": 11, "font-weight": 700}));
      y += 26;
      for (const action of entries) {
        const row = svg("g", {class: "bc-timeline-action", "data-action": action.id});
        const status = M.actionState(action, snap, outcome);
        row.append(svg("rect", {x: 16, y, width: width - 32, height: 38,
          fill: action.id === selected ? "#e2eefb" : "transparent"}),
        graphicText(23, y + 14, `${action.id} · ${String(action.tool || "").replace(/_Tool$/, "").replaceAll("_", " ").slice(0, 19)}`, {"font-weight": 700}),
        graphicText(23, y + 29, status, {"font-size": 9}));
        const slot = actionOrder.indexOf(action.id);
        for (const [dates, ink, yy] of [[schedule.root, "#758395", y + 4], [schedule.continuation, "#265c9f", y + 6]]) {
          const modelStart = M.number(dates?.[slot]);
          if (modelStart === null || startDate === null || (snap.time !== Infinity && startDate > snap.time)) continue;
          const start = startDate + modelStart;
          if (dates === schedule.root) {
            if (start >= from && start <= end) row.append(svg("line", {x1: x(start), x2: x(start), y1: yy, y2: yy + 13, stroke: ink, "stroke-width": 2}));
          } else {
            const duration = M.number(durations[action.id]);
            if (duration !== null && start <= end && start + duration >= from) {
              row.append(wallTitle(svg("rect", {x: x(start), y: yy, width: Math.max(1, x(start + duration) - x(start)),
                height: 7, rx: 2, fill: "none", stroke: ink, "stroke-dasharray": "3 2"}),
              `Accepted start ${seconds(start)} · duration envelope ${seconds(duration)}`));
            }
          }
        }
        for (const task of attempted.filter((item) => item.action === action.id)) {
          const start = M.getStart(task), finish = M.getFinish(task), release = M.getRelease(task);
          const observedFinish = finish === null ? (snap.time === Infinity ? start : elapsedTime) : Math.min(finish, elapsedTime);
          if (start > end || observedFinish < from) continue;
          const color = task.ok === false && finish <= elapsedTime ? "#ae3946" : task.speculative ? "#bc6f16" : "#2865ae";
          row.append(wallTitle(svg("rect", {x: x(start), y: y + 17, width: Math.max(1.8, x(observedFinish) - x(start)),
            height: 12, rx: 2, fill: color}), `Attempt ${task.attempt || 1} · start ${seconds(start)} · artifact ${seconds(finish)}`));
          if (release !== null && finish !== null && finish <= elapsedTime && release >= from) {
            if (release > finish) row.append(svg("line", {x1: x(finish), x2: x(Math.min(release, elapsedTime)), y1: y + 23, y2: y + 23,
              stroke: "#147256", "stroke-dasharray": "4 2", "stroke-width": 2}));
            if (release <= elapsedTime && release <= end) {
              const px = x(release);
              row.append(wallTitle(svg("polygon", {points: `${px},${y + 17} ${px + 5},${y + 23} ${px},${y + 29} ${px - 5},${y + 23}`,
                fill: task.probe ? "#138064" : "#203b56"}), `${task.probe ? "Observation" : "Artifact observable"} ${seconds(release)}`));
            }
          }
        }
        if (selectAction) svgButton(row, () => selectAction(action.id), `Inspect timeline action ${action.id}`);
        diagram.append(row);
        y += 41;
      }
    }
    const deadline = M.number(outcome.deadline_s);
    const ready = M.first(outcome.timing?.evidence_ready_s, outcome.evidence_ready_s);
    for (const [time, description, color] of [[deadline, "Evidence deadline", "#a12f41"], [ready, "Evidence ready", "#167358"]]) {
      if (time === null || time < from || time > end || (time === ready && time > elapsedTime)) continue;
      const px = x(time);
      diagram.append(wallTitle(svg("line", {x1: px, y1: 73, x2: px, y2: height - 19,
        stroke: color, "stroke-width": 1.5, "stroke-dasharray": time === deadline ? "5 3" : "2 3"}), `${description} ${seconds(time)}`));
      if (time === ready) diagram.append(svg("polygon", {points: `${px - 5},68 ${px + 5},68 ${px},76`, fill: color}));
    }
    if (snap.time !== Infinity && elapsedTime >= from && elapsedTime <= end) {
      diagram.append(svg("line", {x1: x(elapsedTime), x2: x(elapsedTime), y1: 70, y2: height - 17, stroke: "#274b7c", opacity: 0.5}));
    }
    return diagram;
  }

  function episodeRecord(record, episode) {
    if (!episode) return record;
    return {
      ...record,
      record: {...record.record, method_name: `${record.record.method_name} · episode ${episode.episode}`},
      plan: episode.plan || {},
      timeline: episode.timeline || [], decisions: episode.decisions || [], duration_context: episode.duration_context,
      outcome: {...episode, budget: episode.budget_cap, deadline_s: episode.episode_deadline_s,
        committed: episode.cost?.committed_credits},
    };
  }

  function current() { return episodeRecord(view.record, view.episode); }
  function snapshot() { return M.frame(current(), view.at); }
  function selectAction(action) {
    view.action = action;
    renderPanel();
    id("action-detail")?.focus({preventScroll: true});
  }

  function actionDetails(host, record, snap) {
    const action = M.actions(record).find((item) => item.id === view.action);
    const detail = html("aside", null, "bc-action-detail");
    detail.id = "bc-action-detail";
    detail.tabIndex = -1;
    if (!action) {
      detail.append(html("p", "Select an action in the graph or timeline.", "muted"));
      host.append(detail); return;
    }
    heading(detail, `${action.id} · ${label(action.tool)}`, M.actionState(action, snap, record.outcome));
    const selection = snap.decision.selected?.find?.((value) => value.action === action.id);
    const deferral = snap.decision.rejected?.find?.((value) => value.action === action.id);
    const schedule = M.schedule(record, snap, view.scenario);
    const position = M.scheduleActions(record).findIndex((item) => item.id === action.id);
    const worlds = record.plan?.worlds || [];
    const present = worlds.map((world) => world.name);
    const requiredIn = worlds.filter((world) => (action.guards || []).every(([probe, value]) => world.outcomes?.[probe] === value))
      .map((world) => world.name);
    const support = snap.decision.elastic?.history?.support || snap.decision.support;
    detail.append(facts([
      ["Agent", action.worker || view.episode?.agent_id], ["Pool", action.pool],
      ["Acquisition credits", action.charge], ["Physical prerequisites", action.depends_on?.join(", ") || "None recorded"],
      ["Observation guards", action.guards?.map(([probe, value]) => `${probe} = ${value}`).join(", ") || "None recorded"],
      ["Speculation authorized", action.speculative_ok], ["Probe", action.probe],
      ["Compatible scenarios", support?.map((index) => present[index] || index).join(", ")],
      ["Known observations", Object.entries(snap.observations).map(([probe, value]) => `${probe} = ${value}`).join(", ")],
      ["Required in declared scenarios", worlds.length ? requiredIn.join(", ") || "None" : null],
      ["Root start · schedule clock", seconds(schedule.root?.[position])],
      ["Accepted start · schedule clock", seconds(schedule.continuation?.[position])],
      ["Recorded dispatch or deferral", selection?.reason || selection?.code || deferral?.reason || deferral?.code],
      ["Recorded scheduling mode", snap.decision.timed_mode === "VERIFIED_WAITING"
        ? "Verified waiting witness" : snap.decision.timed_mode],
      ["Realized required action", snap.time === Infinity && record.outcome?.attribution?.realized_outcome_known
        ? record.outcome.attribution.required_actions?.includes(action.id) : null],
    ]));
    for (const attempt of snap.attempts.filter((item) => item.action === action.id)) {
      const now = snap.time;
      const finish = M.getFinish(attempt), backendStart = M.number(attempt.backend_started_s), responded = M.number(attempt.backend_responded_s);
      const release = M.getRelease(attempt);
      detail.append(facts([
        [`Attempt ${attempt.attempt || 1} · commitment`, seconds(M.getStart(attempt))],
        [record.execution === "physical" ? "Actual artifact ready" : "Modeled completion", seconds(finish !== null && finish <= now ? finish : null)],
        ["Backend service duration", seconds(backendStart !== null && responded !== null && responded <= now ? responded - backendStart : null)],
        ["Artifact observable", seconds(release !== null && release <= now ? release : null)],
        ["Commitment reason", attempt.reason], ["Charged credits", attempt.charge],
      ]));
    }
    if (action.arguments) detail.append(raw("Recorded tool arguments", action.arguments));
    const deduction = snap.decision.deductions || snap.decision.planning?.deductions;
    if (deduction) detail.append(raw("Recorded deduction or deduction summary", deduction));
    const forced = snap.decision.forced_acquisitions;
    if (Array.isArray(forced) && forced.length) detail.append(raw("Recorded forced-acquisition deductions", forced));
    const candidates = snap.decision.speculative_candidates;
    if (Array.isArray(candidates) && candidates.length) detail.append(raw("Heuristic speculative candidates", candidates));
    if (!deduction) detail.append(html("p", "Latest-start or necessity certificate unavailable at this event.", "muted"));
    host.append(detail);
  }

  function schedulePanel(host, record, snap) {
    const actions = M.actions(record);
    const schedule = M.schedule(record, snap, view.scenario);
    if (!record.timeline.length && !record.decisions.length) {
      heading(host, "Scheduling", "Per-action scheduling and verification records are unavailable.");
      if (record.outcome?.elastic_counters || record.outcome?.audits) host.append(raw("Recorded scheduler diagnostics", record.outcome));
      return;
    }
    const title = heading(host, "Scheduling timeline");
    const tools = html("div", null, "bc-tools");
    const zoom = html("select");
    zoom.setAttribute("aria-label", "Timeline zoom");
    select(zoom, [["1", "Fit"], ["2", "2×"], ["4", "4×"]], String(view.zoom));
    zoom.onchange = () => { view.zoom = Number(zoom.value); renderPanel(); };
    tools.append(zoom);
    const worlds = record.plan?.worlds || [];
    const recordedSupport = snap.decision.elastic?.history?.support || snap.decision.support;
    const scenarioIds = [...new Set([...worlds.keys(), ...(recordedSupport || []), ...(schedule.accepted?.rows || []).map(([world]) => world)])];
    if (scenarioIds.length > 1) {
      const scenario = html("select");
      scenario.setAttribute("aria-label", "Schedule scenario");
      select(scenario, scenarioIds.map((index) => [String(index), worlds[index]?.name || `Scenario ${index}`]), String(view.scenario));
      scenario.onchange = () => { view.scenario = Number(scenario.value); renderPanel(); };
      tools.append(scenario);
    }
    const graph = gantt(record, snap, {zoom: view.zoom, scenario: view.scenario, selectAction, selected: view.action});
    tools.append(button("Export timeline SVG", () => {
      const end = view.at === Infinity ? limit(record) : view.at;
      saveGraphic(`${record.record.id}-timeline`, gantt(record, snap, {from: Math.min(view.from, end), to: end,
        scenario: view.scenario, zoom: view.zoom}), record);
    }));
    title.append(tools);
    host.append(scrollGraphic(graph));
    host.append(facts([
      ["Initial verified root", schedule.rootSchedule?.identity || schedule.rootSchedule?.status || (schedule.root ? "Schedule rows recorded" : null)],
      ["Root start table", schedule.root ? schedule.rootSchedule?.basis || "Recorded" : "Unavailable in the retained trace"],
      ["Current accepted continuation", schedule.recovering ? "Invalidated · budget-protected recovery" : schedule.accepted?.kind],
      ["Schedule origin", seconds(M.first(...record.decisions.map((d) => d.planning?.physical_timing?.protected_origin_s)))],
      ["Recorded verification", schedule.accepted?.certificate?.status],
      ["Clock", record.execution === "physical" ? "Physical scheduling seconds" : "Modeled scheduling seconds"],
    ]));
    if (actions.length) actionDetails(host, record, snap);
    if (view.currentEvent) {
      const selected = view.currentEvent;
      heading(host, selected.title, seconds(selected.time));
      host.append(raw("Event record", selected.detail));
    }
  }

  function planPanel(host, record, snap) {
    const actions = M.actions(record);
    const title = heading(host, "Conditional investigation plan", record.plan_source);
    if (actions.length) {
      const graph = planDiagram(actions, snap, record, selectAction, view.action);
      title.append(button("Export plan SVG", () => saveGraphic(`${record.record.id}-plan`, graph, record)));
      host.append(scrollGraphic(graph));
      actionDetails(host, record, snap);
      const worlds = record.plan?.worlds || [];
      if (worlds.length) host.append(raw("Declared scenario outcomes and probabilities or weights", worlds));
      if (snap.time === Infinity && record.outcome.attribution?.required_actions) {
        host.append(raw("Required actions for the observed outcome", record.outcome.attribution.required_actions));
      }
    } else host.append(html("p", "A graphable plan is unavailable in this record.", "muted"));
    if (record.generation) host.append(raw("Agent declaration", record.generation));
    if (record.candidate) host.append(facts([
      ["Eligibility", record.candidate.disposition], ["Recorded reason", record.candidate.reason],
      ["Conditional", record.candidate.conditional], ["Physically executable", record.candidate.physically_executable],
    ]), raw("Eligibility assessment", record.candidate));
    if (record.plan?.branches?.length) host.append(raw("Recorded agent plan", record.plan));
  }

  function budgetPanel(host, record, snap) {
    const outcome = record.outcome, complete = snap.time === Infinity;
    const autonomous = view.record?.record?.id.startsWith("autonomous.") && !view.episode;
    heading(host, autonomous ? "Autonomous trajectory limits" : "Acquisition budget");
    if (!autonomous) {
      host.append(facts([
        ["Total credits", outcome.budget], ["Committed credits", snap.committed], ["Unspent credits", snap.unspent],
        ["Reserved for future obligations at last decision", snap.reserved], ["Unreserved at last decision", snap.unreserved],
        ["Necessary credits", complete ? outcome.cost?.necessary_credits ?? outcome.attribution?.required_credits_paid : null],
        ["Unnecessary credits", complete ? outcome.attribution?.unnecessary_credits ?? outcome.unnecessary_credits : null],
        ["Failed-attempt credits", complete ? outcome.cost?.failed_credits : null],
        ["Retry credits", complete ? outcome.cost?.retry_credits : null],
        ["Uncharged refusals", complete ? outcome.attribution?.budget_refused_actions?.join(", ") || null : null],
        ["Budget respected", complete ? outcome.budget_respected : null],
      ]));
      host.append(html("p", "Acquisition credits are charged on commitment. Subsequent observations can release a reservation for future work.", "muted"));
    }
    if (autonomous && (record.agent?.budgets?.global || outcome.ledger)) {
      const ledger = record.agent?.budgets?.global || outcome.ledger;
      host.append(facts(Object.entries(ledger).map(([key, value]) => [label(key), `${value.used} used / ${value.limit} limit`])));
    }
    const resource = outcome.resources || {};
    heading(host, "Resource pools");
    const pools = Object.entries(resource.capacities || {});
    host.append(pools.length ? facts(pools.map(([pool, capacity]) => [pool,
      `Capacity ${capacity} · ${complete ? `recorded peak ${val(resource.peak_in_use?.[pool])}`
        : `occupancy ${snap.occupancy[pool] || 0} across recorded resource intervals`}`]))
      : html("p", "Resource pool capacities are unavailable.", "muted"));
    heading(host, "Deadlines and outcomes");
    host.append(facts([
      [autonomous ? "Trajectory deadline" : "Evidence deadline", seconds(outcome.deadline_s)],
      ["Recorded elapsed scheduling time", seconds(complete
        ? M.first(outcome.timing?.drain_s, outcome.episode_wall_s, view.events.at(-1)?.time)
        : snap.time)],
      ["Required evidence complete", complete ? outcome.evidence_complete : null],
      ["Required-evidence completion", complete ? seconds(outcome.timing?.completion_s ?? outcome.completion_s) : null],
      ["Legally observable evidence ready", complete ? seconds(outcome.timing?.evidence_ready_s ?? outcome.evidence_ready_s) : null],
      ["Final answer ready", complete ? seconds(outcome.timing_answer?.answer_ready_s) : null],
      ["Autonomous trajectory runtime", seconds(view.record?.outcome?.latency_s)],
      ["Trajectory deadline", view.episode ? seconds(view.record?.outcome?.deadline_s) : undefined],
      ["Scheduler overhead", complete ? seconds(outcome.timing?.scheduler_seconds ?? outcome.scheduler_s) : null],
      ["Verification overhead", complete ? seconds(outcome.verify_seconds ?? outcome.scheduling?.elastic?.verify_seconds?.total) : null],
      ["Modeled completion including compute", complete ? seconds(outcome.completion_with_compute_s) : null],
      ["Deadline met", complete ? outcome.deadline_met : null], ["Joint scheduling success", complete ? outcome.joint_success : null],
    ]));
  }

  function timingEdits(host, record, snap) {
    heading(host, "Verification and recovery");
    const seen = new Map();
    for (const decision of snap.decisions) {
      for (const item of decision.elastic?.receipts || []) seen.set(item.receipt, [item, true, M.getDecisionTime(decision)]);
      for (const item of decision.elastic?.rejections || []) seen.set([decision, item], [item, false, M.getDecisionTime(decision)]);
    }
    for (const [entry, accepted, time] of seen.values()) {
      const item = raw(`${entry.kind} · ${accepted ? "Accepted" : "Rejected"} · ${seconds(time)}`, entry);
      item.classList.add(accepted ? "bc-accepted" : "bc-rejected");
      item.dataset.decision = entry.kind;
      const checks = entry.checks || {};
      const details = facts([
        ["Verifier result", entry.certificate?.status || entry.verifier?.status],
        ["Recorded reason", entry.reason || entry.certificate?.reason],
        ["Information protection", checks.protection],
        ["Pathwise check", checks.pathwise],
        ["Root acquisition containment", checks.root_contained],
        ["Shift", seconds(checks.shift_s ?? entry.shift_s)],
        ["Advanced actions", (checks.advanced || entry.advanced)?.join?.(", ")],
      ]);
      item.insertBefore(details, item.lastChild);
      const before = checks.base_rows || [];
      const after = entry.rows || [];
      const actions = M.scheduleActions(record);
      const changes = [];
      for (const [world, times] of after) {
        const base = before.find(([i]) => i === world)?.[1] || [];
        times.forEach((next, index) => {
          if (base.length && next !== base[index]) changes.push([`${actions[index]?.id || index} · scenario ${world}`,
            `${seconds(base[index])} → ${seconds(next)}`]);
        });
      }
      if (changes.length) item.insertBefore(facts(changes), item.lastChild);
      if (entry.violations?.length) {
        item.insertBefore(facts(entry.violations.map((rule) => [
          `${actions[rule.probe]?.id || rule.probe} → ${actions[rule.action]?.id || rule.action} · scenario ${rule.world}`,
          `${label(rule.rule)} · lead ${seconds(rule.old_lead)} → ${seconds(rule.new_lead)}`,
        ])), item.lastChild);
      }
      host.append(item);
    }
    if (!seen.size) host.append(html("p", "Independent continuation verification receipts are unavailable at this position.", "muted"));
    const timed = view.events.filter((event) => event.kind === "verification" && event.time <= snap.time);
    for (const event of timed.filter((event) => event.detail.event)) {
      const detail = raw(`${label(event.title)} · ${seconds(event.time)}`, event.detail);
      host.append(detail);
    }
    if (snap.time === Infinity && record.outcome.fallback?.active) host.append(raw("Recorded recovery transition", record.outcome.fallback));
    if (snap.time === Infinity && record.outcome.invalidation) host.append(raw("Recorded witness invalidation", record.outcome.invalidation));
  }

  async function imageUrl(record, asset) {
    const key = `${record.record.id}/${asset}`;
    if (!view.objectUrls.has(key)) {
      const task = api(`${endpoint(record.record.id)}/assets/${encodeURIComponent(asset)}`)
        .then((response) => response.blob()).then((blob) => URL.createObjectURL(blob));
      view.objectUrls.set(key, task);
      if (view.objectUrls.size > 72) {
        const oldest = view.objectUrls.keys().next().value;
        view.objectUrls.get(oldest).then(URL.revokeObjectURL, () => {});
        view.objectUrls.delete(oldest);
      }
    }
    return view.objectUrls.get(key);
  }

  function imageDialog(url, title) {
    const modal = id("image-dialog");
    id("image-title").textContent = title;
    const img = id("image-full");
    img.src = url; img.alt = title;
    id("save-image").href = url;
    id("save-image").download = "";
    const slider = id("image-zoom");
    slider.value = "100";
    img.style.width = "100%";
    slider.oninput = () => { img.style.width = `${slider.value}%`; };
    modal.showModal();
  }

  function evidenceImage(record, asset, title, available, overlay = null) {
    const figure = html("figure", null, "bc-image");
    const caption = html("figcaption", title);
    if (!available) { figure.append(html("p", "Artifact unavailable", "muted"), caption); return figure; }
    const open = button("", () => { if (photo.src) imageDialog(photo.src, title); }, "bc-image-open");
    open.setAttribute("aria-label", `Enlarge ${title}`);
    const photo = html("img");
    photo.alt = title;
    photo.decoding = "async";
    open.append(photo);
    if (overlay) {
      const {width, height, box, detections = []} = overlay;
      const picture = svg("svg", {viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true"});
      const draw = (rect, stroke) => svg("rect", {x: rect[0], y: rect[1], width: rect[2] - rect[0], height: rect[3] - rect[1],
        fill: "none", stroke, "stroke-width": 2.5, "vector-effect": "non-scaling-stroke"});
      if (box) picture.append(draw(box, "#ffb42c"));
      for (const detection of detections) {
        picture.append(draw(detection.box, "#5af2c0"));
        if (detection.name) picture.append(graphicText(detection.box[0], Math.max(12, detection.box[1] - 3), detection.name,
          {fill: "white", stroke: "#16322c", "stroke-width": 3, "paint-order": "stroke", "font-size": Math.max(10, width / 63)}));
      }
      open.append(picture);
    }
    figure.append(open, caption);
    imageUrl(record, asset).then((url) => { photo.src = url; }).catch(() => {
      open.replaceWith(html("p", "Artifact unavailable", "muted"));
    });
    return figure;
  }

  function assetRefs(value, refs = new Set()) {
    if (Array.isArray(value)) value.forEach((item) => assetRefs(item, refs));
    else if (value && typeof value === "object") {
      if (typeof value.artifact_ref === "string") refs.add(value.artifact_ref);
      Object.values(value).forEach((item) => assetRefs(item, refs));
    }
    return refs;
  }

  function evidencePanel(host, record, snap) {
    heading(host, "Visual evidence");
    const images = html("div", null, "bc-images");
    const aliases = record.agent?.aliases || {};
    const input = record.task?.images || [];
    const artifacts = record.agent?.artifacts || [];
    const byId = new Map(artifacts.map((item) => [item.id, item]));
    for (const task of input) {
      const original = byId.get(aliases[task.alias]);
      images.append(evidenceImage(record, original?.available ? original.id : task.alias, `Original · ${task.alias}`,
        original?.available || task.available));
    }
    if (!input.length) images.append(html("p", record.task?.unavailable || "Original visual input unavailable.", "muted"));
    host.append(images);
    const availableCrops = record.crops?.filter((crop) => snap.attempts.some((task) =>
      task.action === crop.action && M.getFinish(task) !== null && M.getFinish(task) <= snap.time));
    for (const crop of availableCrops || []) {
      const task = input.find((item) => item.alias === crop.source);
      const pair = html("div", null, "bc-images bc-pair");
      pair.append(evidenceImage(record, crop.source, `Source · ${crop.source} · selected region`, task.available, {...task, box: crop.box}),
        evidenceImage(record, crop.id, `${crop.action} · reconstructed from recorded crop arguments`, true));
      host.append(pair);
    }
    const sequence = view.agentPosition;
    const event = view.agentEvent;
    const result = event?.payload?.canonical_result || event?.payload?.result;
    const referenced = event ? assetRefs(event.payload) : null;
    const events = (record.agent?.events || []).filter((item) => item.sequence <= sequence);
    const lineage = event && window.StudioLineage.buildLineage(events, {artifacts: Object.fromEntries(byId), aliases});
    const invocation = lineage?.invocations.get(lineage.byEvent.get(event.event_id));
    if (invocation) {
      const pair = html("div", null, "bc-images bc-pair");
      for (const key of invocation.inputKeys) {
        const source = lineage.images.get(key);
        const artifact = byId.get(source.artifactId);
        const detected = invocation.detections?.frameKey === key && invocation.detections.toInput ? invocation.detections : null;
        const detections = detected ? detected.boxes.map((box, i) => ({
          box: window.StudioGeometry.applyBox(detected.toInput, box),
          name: detected.labels[i] || event.payload?.canonical_result?.query || String(i + 1),
        })) : [];
        const crop = invocation.roi?.frameKey === key && invocation.roi.verified ? invocation.roi.cropBox : null;
        const overlay = source.width && source.height && (crop || detections.length)
          ? {...source, box: crop, detections} : null;
        pair.append(evidenceImage(record, source.artifactId, `Recorded tool input · ${source.registryId}`, artifact?.available, overlay));
      }
      for (const key of invocation.outputKeys) {
        const value = lineage.images.get(key);
        const artifact = byId.get(value.artifactId);
        pair.append(evidenceImage(record, value.artifactId, `Returned ${value.kind} · ${value.registryId}`, artifact?.available));
      }
      if (pair.childElementCount) host.append(pair);
      if (invocation.error) host.append(html("p", `Recorded tool failure · ${val(invocation.error)}`, "muted"));
    }
    for (const reference of event?.artifact_refs || []) {
      const key = typeof reference === "string" ? reference : reference.artifact_id || reference.artifact_ref;
      if (key) referenced.add(key);
    }
    const byEvent = new Map(events.map((item) => [item.event_id, item]));
    const intermediates = artifacts.filter((item) => item.artifact_type !== "source_image"
      && byEvent.has(item.source_event_id)
      && (!event || referenced.has(item.id) || item.source_event_id === event.event_id));
    if (result) host.append(raw("Recorded tool result", result));
    if (intermediates.length) {
      const outputs = html("div", null, "bc-images");
      for (const item of intermediates) {
        const source = byId.get(item.source_image_id);
        const eventType = byEvent.get(item.source_event_id)?.tool_name;
        const meta = item.transform_metadata || {};
        const visual = evidenceImage(record, item.id, `${label(eventType || item.artifact_type)} · ${item.source_agent_id || "recorded tool"}`, item.available);
        if (source) {
          const pair = html("div", null, "bc-images bc-pair");
          const crop = meta.crop_box_pixels || meta.pixel_box || meta.crop_box;
          pair.append(evidenceImage(record, source.id, "Recorded source image", source.available,
            Array.isArray(crop) && source.width && source.height ? {...source, box: crop} : null), visual);
          outputs.append(pair);
        } else outputs.append(visual);
      }
      host.append(outputs);
    } else if (!availableCrops?.length) host.append(html("p", "Intermediate visual payloads are unavailable at this position.", "muted"));
    if (event) host.append(button("Show all recorded artifacts", () => { view.agentEvent = null; renderPanel(); }));
  }

  function classification(type) {
    if (/MEMORY|EVIDENCE/.test(type)) return "Evidence memory";
    if (/VERIF/.test(type)) return "Verification";
    if (/SCHEDULER|PLAN_SELECTED|PLAN_EXECUTION/.test(type)) return "Scheduler";
    if (/TOOL/.test(type)) return "Tool";
    return "Agent";
  }

  function agentPanel(host, record) {
    heading(host, "Agent trajectory");
    const agent = record.agent || {};
    const events = agent.events || [];
    if (!events.length) {
      if (agent.single && Object.keys(agent.single).length) host.append(raw("Single-agent trajectory summary", agent.single));
      else host.append(html("p", "An agent message trajectory is unavailable for this record.", "muted"));
      if (record.generation) host.append(raw("Recorded planner declaration", record.generation));
      return;
    }
    const actors = Object.entries(agent.actors || {});
    if (actors.length) host.append(facts(actors.map(([name, item]) => [name, item.role || "Recorded actor"])));
    const roles = [...new Set(events.map((event) => event.agent_id).filter(Boolean))];
    const controls = html("div", null, "bc-tools");
    const filter = html("select"); filter.setAttribute("aria-label", "Agent filter");
    select(filter, [["", "All participating agents"], ...roles.map((role) => [role, role])], view.agent);
    filter.onchange = () => { view.agent = filter.value; view.eventPage = 0; renderPanel(); };
    const position = html("input"); position.type = "range"; position.min = "-1";
    position.max = String(events.length - 1);
    position.value = String(view.agentPosition === Infinity ? events.length - 1 : events.findIndex((event) => event.sequence === view.agentPosition));
    position.setAttribute("aria-label", "Agent replay position");
    position.onchange = () => {
      view.agentPlaying = 0;
      view.agentPosition = Number(position.value) >= events.length - 1
        ? Infinity : events[Number(position.value)]?.sequence ?? -1;
      view.eventPage = 0; renderPanel(); renderOutcome();
    };
    controls.append(filter, position, html("span", `Event ${Number(position.value) + 1} / ${events.length}`, "muted"));
    const playbackButton = button("Replay agents", async (event) => {
      if (view.agentPlaying) { view.agentPlaying = 0; event.currentTarget.textContent = "Replay agents"; return; }
      const playback = ++view.play;
      view.agentPlaying = playback;
      const initial = view.agentPosition === Infinity ? -1 : Number(position.value);
      const speed = Number(id("speed").value);
      for (let i = initial + 1; i < events.length && view.agentPlaying === playback && view.play === playback; i += 1) {
        if (i) await wait(Math.min(60000, 1000 * elapsed(events[i], Date.parse(events[i - 1].timestamp)) / speed) || 0);
        if (view.agentPlaying !== playback || view.play !== playback) break;
        view.agentPosition = i === events.length - 1 ? Infinity : events[i].sequence;
        view.eventPage = 0; renderPanel(); renderOutcome();
      }
      if (view.agentPlaying === playback) { view.agentPlaying = 0; renderPanel(); }
    });
    playbackButton.disabled = !events.every((event) => Number.isFinite(Date.parse(event.timestamp)));
    if (playbackButton.disabled) playbackButton.title = "Recorded agent events lack timestamps. Use the replay position control.";
    controls.append(playbackButton);
    if (view.agentPlaying === view.play && view.agentPlaying) controls.lastChild.textContent = "Pause agents";
    host.append(controls);
    const subset = events.filter((event) => event.sequence <= view.agentPosition && (!view.agent || event.agent_id === view.agent));
    const pages = Math.max(1, Math.ceil(subset.length / 18));
    const page = Math.min(view.eventPage, pages - 1);
    controls.append(button("Newer", () => { view.eventPage = Math.max(0, page - 1); renderPanel(); }),
      button("Older", () => { view.eventPage = Math.min(pages - 1, page + 1); renderPanel(); }));
    const start = Date.parse(events[0].timestamp);
    const list = html("ol", null, "bc-events");
    for (const event of subset.slice().reverse().slice(page * 18, (page + 1) * 18)) {
      const node = html("li");
      const panel = raw(`#${event.sequence} · ${seconds(elapsed(event, start))} · ${classification(event.event_type)} · ${event.agent_id || "run"} · ${event.summary || label(event.event_type)}`,
        event.payload || {});
      const payload = event.payload || {};
      if (payload.content) panel.insertBefore(html("p", typeof payload.content === "string" ? payload.content : JSON.stringify(payload.content),
        "bc-message"), panel.lastChild);
      if (event.tool_name || event.artifact_refs?.length) {
        panel.insertBefore(button("Inspect visual evidence", () => { view.agentEvent = event; showTab("evidence"); }), panel.lastChild);
      }
      if (payload.decision?.verified_execution) panel.insertBefore(button("Open scheduler episode", () => {
        const episode = record.episodes?.find((item) => item.episode === payload.decision.verified_execution.episode
          && (!payload.plan_id || item.plan_id === payload.plan_id));
        if (episode) { chooseEpisode(episode); showTab("schedule"); }
      }), panel.lastChild);
      node.append(panel);
      list.append(node);
    }
    host.append(list);
  }

  async function comparePanel(host, record) {
    heading(host, "Matched policy executions", "Same archived plan, operating point, budget and deadline. Each policy retains its recorded execution times.");
    const methods = [record.record.method, ...view.against.filter((method) => method !== record.record.method)];
    const targets = view.against.length
      ? methods.flatMap((method) => record.matches.filter((item) => item.method === method)) : record.matches;
    const unmatched = view.against.filter((method) => !targets.some((item) => item.method === method));
    if (unmatched.length) host.append(html("p", `No matched execution for ${unmatched.join(", ")}.`, "muted"));
    if (targets.length < 2) {
      host.append(html("p", "A matched policy set is unavailable for this record.", "muted")); return;
    }
    if (!view.matches) {
      host.append(html("p", "Loading matched executions…", "muted"));
      try {
        const matches = await Promise.all(targets.map((item) =>
          (item.id === record.record.id ? Promise.resolve(record) : hosted(endpoint(item.id))).catch(() => ({missing: item}))));
        if (view.record !== record) return;
        view.matches = matches;
        if (view.tab === "compare") renderPanel();
      } catch (error) {
        host.append(html("p", error.message, "muted"));
      }
      return;
    }
    const records = view.matches;
    const scale = Math.max(...records.filter((item) => !item.missing).map(limit));
    host.append(facts([["Question", record.record.question], ["Plan", record.plan?.plan_id],
      ["Operating point", record.record.point], ["Acquisition budget", record.outcome.budget],
      ["Evidence deadline", seconds(record.outcome.deadline_s)]]));
    const grid = html("div", null, "bc-compare-grid");
    for (const item of records) {
      const card = html("article", null, "bc-compare");
      const short = item.missing || item.record;
      card.dataset.method = short.method;
      heading(card, short.method_name, short.method);
      if (item.missing) {
        card.append(html("p", "Record unavailable", "muted"));
      } else {
        const factsNode = facts([
          ["Evidence ready", seconds(item.outcome.timing?.evidence_ready_s ?? item.outcome.evidence_ready_s)],
          ["Acquisition credits", item.outcome.committed], ["Unnecessary credits", item.outcome.attribution?.unnecessary_credits ?? item.outcome.unnecessary_credits],
          ["Joint scheduling success", item.outcome.joint_success],
        ]);
        card.append(factsNode, button("Open execution", () => openRecord(short.id)));
        if (item.timeline.length) {
          const node = gantt(item, M.frame(item), {scale});
          card.append(scrollGraphic(node), button("Export SVG", () => saveGraphic(`${short.id}-timeline`, node, item)));
        } else card.append(html("p", "Timeline unavailable for this execution.", "muted"));
      }
      grid.append(card);
    }
    host.append(grid);
    host.append(button("Export matched timeline SVG", () => {
      const charts = records.filter((item) => item.timeline?.length).map((item) => gantt(item, M.frame(item), {scale}));
      const combined = graphic(900, charts.reduce((total, node) => total + Number(node.getAttribute("height")), 0), "Matched execution timelines");
      let y = 0;
      for (const node of charts) { node.setAttribute("y", y); y += Number(node.getAttribute("height")); combined.append(node); }
      saveGraphic(`${record.record.id}-comparison`, combined, record);
    }));
  }

  function renderPanel() {
    if (!view.record) return;
    const panel = id("panel");
    const x = panel.querySelector(".bc-svg-scroll")?.scrollLeft || 0;
    const host = html("div");
    const record = current(), frame = snapshot();
    switch (view.tab) {
      case "plan": planPanel(host, record, frame); break;
      case "budget": budgetPanel(host, record, frame); break;
      case "verification": timingEdits(host, record, frame); break;
      case "evidence": evidencePanel(host, view.record, frame); break;
      case "trajectory": agentPanel(host, view.record); break;
      case "compare": comparePanel(host, view.record); break;
      default: schedulePanel(host, record, frame);
    }
    panel.replaceChildren(host);
    const scroll = panel.querySelector(".bc-svg-scroll");
    if (scroll) scroll.scrollLeft = x;
  }

  function showTab(tab, render = true) {
    view.tab = tab;
    if (view.record) archiveLocation(view.record.record.id, view.record.record.id.split(".")[0], tab, view.against);
    for (const item of id("tabs").querySelectorAll("button")) item.setAttribute("aria-pressed", String(item.dataset.tab === tab));
    if (render) renderPanel();
  }

  function renderOutcome() {
    if (!view.record) return;
    const outcome = view.record.outcome;
    const overall = view.at === Infinity && view.agentPosition === Infinity;
    const end = M.number(outcome.timing_answer?.answer_ready_s);
    const fullyVisible = overall || (end !== null && view.at >= end);
    const score = outcome.scoring || {};
    id("outcome").replaceChildren(facts([
      ["Prediction", fullyVisible ? outcome.final_answer : "Pending at this replay position"],
      ["Reference answer", fullyVisible ? outcome.reference : null],
      ["Recorded evaluation", fullyVisible ? score.scorer : null],
      ["Correct", fullyVisible ? outcome.correct : null],
      ["Official score", fullyVisible ? outcome.official_score : null],
    ]));
  }

  function updateReplay() {
    const slider = id("scrub");
    slider.min = "-1"; slider.max = String(view.events.length);
    const index = view.at === Infinity ? view.events.length : view.currentEvent ? view.events.indexOf(view.currentEvent) : -1;
    slider.value = String(index);
    slider.disabled = !view.events.length;
    id("replay").hidden = !view.events.length;
    id("clock").textContent = index >= view.events.length ? "Recorded outcome"
      : index < 0 ? "Before first event" : `${seconds(view.at)} · ${view.events[index].title}`;
    id("event-list").value = String(index);
  }

  function seek(index, playing = false) {
    if (!playing) { view.play += 1; id("play").textContent = "Play"; }
    view.currentEvent = view.events[index] || null;
    view.at = index >= view.events.length ? Infinity : (view.currentEvent?.time ?? -Infinity);
    if (view.currentEvent?.action) view.action = view.currentEvent.action;
    updateReplay(); renderPanel(); renderOutcome();
  }

  async function play() {
    const control = id("play");
    if (control.textContent === "Pause") { view.play += 1; control.textContent = "Play"; return; }
    const key = ++view.play;
    control.textContent = "Pause";
    let i = Number(id("scrub").value);
    if (i >= view.events.length) i = -1;
    const multiplier = Number(id("speed").value);
    while (i < view.events.length) {
      const now = view.events[i]?.time ?? 0;
      const next = view.events[i + 1]?.time ?? now;
      let delay = Math.max(0, (next - now) * 1000 / multiplier);
      while (delay > 0 && key === view.play) {
        const chunk = Math.min(250, delay);
        await wait(chunk);
        delay -= chunk;
      }
      if (key !== view.play) return;
      i += 1; seek(i, true);
    }
    control.textContent = "Play";
  }

  function chooseEpisode(episode) {
    view.episode = episode || null;
    view.events = M.steps(current());
    view.action = ""; view.from = 0; view.scenario = 0;
    id("export-start").textContent = "Set export start";
    const recorded = view.events.map((item, i) => [String(i), `${seconds(item.time)} · ${item.title}${item.action ? ` · ${item.action}` : ""}`]);
    select(id("event-list"), [["-1", "Before first event"], ...recorded, [String(view.events.length), "Recorded outcome"]], String(view.events.length));
    seek(view.events.length);
    if (episode) id("episode").value = String(view.record.episodes.indexOf(episode));
  }

  function archiveLocation(key, population, tab, against = []) {
    const url = new URL(location.href);
    url.searchParams.set("studio", "campaign");
    url.searchParams.set("population", population);
    if (key) url.searchParams.set("record", key);
    else for (const name of ["record", "benchmark", "search"]) url.searchParams.delete(name);
    if (tab) url.searchParams.set("panel", tab);
    else url.searchParams.delete("panel");
    if (against.length) url.searchParams.set("against", against.join(","));
    else url.searchParams.delete("against");
    history.replaceState(null, "", url);
  }

  async function openRecord(key, {tab, against = []} = {}) {
    const token = ++view.selection;
    const population = key.split(".")[0];
    const allowedTab = Array.from(id("tabs").querySelectorAll("button")).some((item) => item.dataset.tab === tab);
    const defaultTab = population === "autonomous" ? "trajectory" : population === "eligibility" ? "plan" : "schedule";
    tab = allowedTab ? tab : defaultTab;
    archiveLocation(key, population, tab, against);
    id("workspace").hidden = false;
    id("record-status").textContent = "Loading archived investigation…";
    id("record-body").hidden = true;
    try {
      const record = await hosted(endpoint(key));
      if (token !== view.selection) return;
      if (record.schema !== "studio.bicas-campaign.v1" || !record.record || !record.outcome
          || !Array.isArray(record.timeline) || !Array.isArray(record.decisions)) {
        throw new Error("Campaign record has an unsupported or malformed schema.");
      }
      view.record = record; view.matches = null; view.against = against;
      view.agentEvent = null; view.agent = ""; view.eventPage = 0; view.agentPosition = Infinity;
      id("record-status").textContent = "";
      id("record-body").hidden = false;
      id("record-name").textContent = `${record.task?.display_name || record.record.dataset || "Investigation"} · ${record.record.question || record.task?.dataset_index || record.record.candidate || "archived record"}`;
      id("record-context").textContent = [record.setting, record.record.method_name, record.record.method, record.record.point,
        record.record.condition, record.record.world === null ? null : `world ${record.record.world}`].filter(Boolean).join(" · ");
      id("question").textContent = record.task?.public_question || record.task?.question || record.task?.unavailable || "Original question unavailable.";
      id("choices").replaceChildren(...Object.entries(record.task?.choices || {}).map(([letter, choice]) => html("li", `${letter}. ${choice}`)));
      id("source").replaceChildren(raw("Trace provenance", record.provenance));
      id("episode-label").hidden = !record.episodes?.length;
      let first = null;
      if (record.record.id.startsWith("autonomous.")) {
        const verified = (record.episodes || []).filter((item) => item.route === "VERIFIED");
        id("activation").textContent = verified.length
          ? `${verified.length} verified episode${verified.length === 1 ? "" : "s"} · ${verified.every((r) => !r.conditional) ? "Nonconditional plan" : "Conditional plan recorded"}`
          : "No frozen verified scheduler activation recorded.";
        first = verified[0] || null;
      } else id("activation").textContent = record.plan_source;
      select(id("episode"), [["", "Whole trajectory"], ...(record.episodes || []).map((item, i) =>
        [String(i), `Episode ${item.episode} · ${item.route || item.status}${item.failure_reason ? ` · ${item.failure_reason}` : ""}`])], "");
      showTab(tab, false);
      chooseEpisode(first);
      for (const item of id("records").querySelectorAll("button")) item.setAttribute("aria-pressed", String(item.dataset.record === key));
    } catch (error) {
      if (token !== view.selection) return;
      id("record-status").textContent = error.message;
    }
  }

  async function catalog(reset = false, dataset = id("dataset").value) {
    if (reset) view.offset = 0;
    const token = ++view.catalog;
    const pop = id("population").value;
    if (!pop) return;
    const query = new URLSearchParams({offset: view.offset, limit: pageSize, dataset,
      method: id("method").value, search: id("search").value.trim(), featured: id("featured").checked});
    id("catalog-status").textContent = "Loading records…";
    try {
      const list = await hosted(`/api/campaign/${encodeURIComponent(pop)}/records?${query}`);
      if (token !== view.catalog) return;
      select(id("dataset"), [["", "All benchmarks"], ...list.datasets.map((name) => [name, name])], query.get("dataset"));
      select(id("method"), [["", "All policies"], ...Object.entries(list.methods)], query.get("method"));
      id("records").replaceChildren(...list.records.map((record) => {
        const node = button("", () => openRecord(record.id), "bc-record");
        node.dataset.record = record.id;
        node.setAttribute("aria-pressed", String(view.record?.record.id === record.id));
        node.append(html("strong", [record.dataset, record.question || record.candidate].filter(Boolean).join(" · ")),
          html("span", [record.method_name, record.point, record.condition, record.world === null ? null : `world ${record.world}`,
            record.case && `Featured ${record.case}`].filter(Boolean).join(" · "), "muted"));
        return node;
      }));
      id("catalog-status").textContent = list.total
        ? `${view.offset + 1}–${Math.min(view.offset + pageSize, list.total)} of ${list.total}`
        : "No records match these filters.";
      id("prev-page").disabled = view.offset === 0;
      id("next-page").disabled = view.offset + pageSize >= list.total;
    } catch (error) {
      if (token === view.catalog) id("catalog-status").textContent = error.message;
    }
  }

  function exportSelection() {
    const record = current();
    if (!record) return;
    const end = view.at;
    const start = Math.min(view.from, end);
    const agentEvents = (view.record.agent?.events || []).filter((item) => item.sequence <= view.agentPosition
      && (!view.agent || item.agent_id === view.agent));
    const selected = {
      schema: record.schema, record: record.record, setting: record.setting, execution: record.execution,
      provenance: record.provenance, question: record.task, plan: record.plan, range_s: [start, end === Infinity ? null : end],
      scheduler_events: view.events.filter((item) => item.time >= start && item.time <= end),
      agent_events: agentEvents, agent_filter: view.agent || null,
      artifacts: view.record.agent?.artifacts?.filter((item) => agentEvents.some((event) => event.event_id === item.source_event_id)),
      reconstructed_crops: record.crops?.filter((item) => view.events.some((event) => event.action === item.action
        && event.kind === "tool" && event.time >= start && event.time <= end)),
      outcome: end === Infinity && view.agentPosition === Infinity ? record.outcome : null,
    };
    save(`${record.record.id || "investigation"}-selection.json`, JSON.stringify(selected, null, 2), "application/json");
  }

  async function connected() {
    if (!mode) {
      id("link").hidden = !state.backend?.features?.includes("bicas_campaign");
      return;
    }
    const query = new URL(location.href).searchParams;
    try {
      const {populations} = await hosted("/api/campaign");
      const selected = query.get("population") || query.get("record")?.split(".")[0] || "development";
      select(id("population"), populations.map((pop) => [pop.id, pop.label, !pop.available]), selected);
      if (!populations.some((pop) => pop.available)) {
        id("catalog-status").textContent = "No evidence was found in the configured campaign directory.";
        return;
      }
      id("population").disabled = false;
      id("search").value = query.get("search") || "";
      catalog(false, query.get("benchmark") || "");
      if (query.get("record")) {
        const against = [...new Set((query.get("against") || "").split(",").filter(Boolean))];
        openRecord(query.get("record"), {tab: query.get("panel"), against});
      }
    } catch (error) { id("catalog-status").textContent = error.message; }
  }

  function live(runId, visible, live, isTerminal) {
    const host = id("live");
    if (!runId || !state.backend?.features?.includes("bicas_campaign") || mode) { host.hidden = true; return; }
    const key = `${runId}/${live ? "live" : "replay"}/${isTerminal}/${visible.filter((item) =>
      ["PLAN_SELECTED", "PLAN_EXECUTION_COMPLETED", "RUN_COMPLETED"].includes(item.event_type)).at(-1)?.sequence || "-"}`;
    if (view.liveKey === key) return;
    view.liveKey = key;
    if (view.liveRun !== runId) { view.liveEpisode = 0; view.liveRun = runId; host.hidden = true; }
    hosted(`/api/runs/${encodeURIComponent(runId)}/bicas-episodes`).then(({episodes}) => {
      if (view.liveKey !== key) return;
      const completed = new Set(visible.filter((event) => event.event_type === "PLAN_EXECUTION_COMPLETED")
        .map((event) => event.payload?.plan_id || event.payload?.decision?.verified_execution?.episode));
      const available = episodes.filter((episode) => (live && isTerminal) || completed.has(episode.plan_id) || completed.has(episode.episode));
      host.hidden = !available.length;
      if (!available.length) return;
      const body = id("live-body");
      body.replaceChildren();
      const choose = html("select");
      choose.setAttribute("aria-label", "Recorded BICAS-VL episode");
      select(choose, available.map((episode, i) => [String(i), `Episode ${episode.episode} · ${episode.route || episode.status}`]), String(view.liveEpisode));
      choose.onchange = () => { view.liveEpisode = Number(choose.value); draw(); };
      const display = html("div");
      body.append(choose, display);
      function draw() {
        const episode = available[view.liveEpisode] || available[0];
        const record = episodeRecord({execution: "physical", record: {method_name: episode.method === "B9" ? "BICAS-VL" : episode.method},
          plan_source: "Recorded agent declaration"}, episode);
        const snapshot = M.frame(record);
        display.replaceChildren(html("p", [episode.route, episode.conditional === false ? "Nonconditional" : null,
          episode.failure_reason].filter(Boolean).join(" · "), "muted"));
        if (record.timeline.length) display.append(scrollGraphic(gantt(record, snapshot)));
        if (episode.cost) display.append(facts([["Episode budget", episode.budget_cap], ["Committed credits", episode.cost.committed_credits],
          ["Evidence deadline", seconds(episode.episode_deadline_s)], ["Evidence ready", seconds(episode.timing?.evidence_ready_s)]]));
        if (record.decisions.length) display.append(raw("Scheduling and continuation receipts", record.decisions));
      }
      draw();
    }).catch(() => { if (view.liveKey === key) host.hidden = true; });
  }

  function setup() {
    document.body.classList.toggle("bc-mode", mode);
    id("home").hidden = !mode;
    if (!mode) return;
    id("archive").hidden = false;
    id("population").onchange = () => {
      id("dataset").value = ""; id("method").value = ""; id("featured").checked = false;
      id("search").value = ""; view.selection += 1; view.play += 1; id("workspace").hidden = true; view.record = null;
      archiveLocation(null, id("population").value); catalog(true);
    };
    for (const key of ["dataset", "method", "featured"]) id(key).onchange = () => catalog(true);
    id("filters").onsubmit = (event) => { event.preventDefault(); catalog(true); };
    id("prev-page").onclick = () => { view.offset -= pageSize; catalog(); };
    id("next-page").onclick = () => { view.offset += pageSize; catalog(); };
    for (const item of id("tabs").querySelectorAll("button")) item.onclick = () => showTab(item.dataset.tab);
    id("episode").onchange = () => chooseEpisode(view.record.episodes[Number(id("episode").value)] && id("episode").value !== ""
      ? view.record.episodes[Number(id("episode").value)] : null);
    id("scrub").oninput = () => seek(Number(id("scrub").value));
    id("event-list").onchange = () => seek(Number(id("event-list").value));
    id("previous").onclick = () => seek(Math.max(-1, Number(id("scrub").value) - 1));
    id("next").onclick = () => seek(Math.min(view.events.length, Number(id("scrub").value) + 1));
    id("play").onclick = play;
    id("export-start").onclick = () => {
      view.from = Number.isFinite(view.at) ? view.at : 0;
      id("export-start").textContent = view.from ? `Export start ${seconds(view.from)}` : "Set export start";
    };
    id("export").onclick = exportSelection;
    id("close-image").onclick = () => id("image-dialog").close();
  }

  window.StudioCampaign = {mode, setup, connected, live};
})();
