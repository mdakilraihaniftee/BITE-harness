/** Campaign interactions run through the existing Studio Chrome harness. */
import assert from "node:assert/strict";

export async function campaignChecks({base, token, send, evaluate, open, screenshot, waitFor, check: report, finish}) {
  const evaluator = process.env.STUDIO_EVALUATOR_TOKEN;
  async function check(name, expression, timeout = 20000) {
    const passed = await waitFor(`(async () => Boolean(await (${expression})))()`, timeout);
    report(name, passed);
    if (!passed) {
      const state = await evaluate("location.href + '\\n' + document.body.innerText.slice(-1400)").catch(() => "");
      throw new Error(`FAILED ${name}: ${state}`);
    }
  }
  async function click(selector) {
    const point = await evaluate(`(() => {
      const node = document.querySelector(${JSON.stringify(selector)});
      node.scrollIntoView({block: "center", inline: "center"});
      const rect = node.getBoundingClientRect();
      return {x: rect.left + rect.width / 2, y: rect.top + rect.height / 2};
    })()`);
    await send("Input.dispatchMouseEvent", {...point, type: "mousePressed", button: "left", clickCount: 1});
    await send("Input.dispatchMouseEvent", {...point, type: "mouseReleased", button: "left", clickCount: 1});
  }
  const view = (tab) => click(`#bc-tabs [data-tab="${tab}"]`);
  const headers = {"X-Studio-Token": token, "Content-Type": "application/json"};
  if (evaluator) headers["X-Studio-Evaluator-Token"] = evaluator;
  const ticketResponse = await fetch(`${base}/api/launch-tickets`, {method: "POST", headers,
    body: JSON.stringify({ttl_seconds: 120, ...(evaluator ? {scopes: ["evaluator"]} : {})})});
  assert(ticketResponse.ok);
  const {ticket} = await ticketResponse.json();
  const go = (path) => send("Page.navigate", {url: base + path});
  async function record(population, search, method) {
    await evaluate(`(() => {
      const pop = document.querySelector('#bc-population');
      if (pop.value !== ${JSON.stringify(population)}) {
        pop.value = ${JSON.stringify(population)};
        pop.dispatchEvent(new Event('change'));
      }
    })()`);
    await check(`method filter for ${population}`, `document.querySelector('#bc-method option[value="${method}"]')`);
    await evaluate(`(() => {
      document.querySelector('#bc-search').value = ${JSON.stringify(search)};
      document.querySelector('#bc-method').value = ${JSON.stringify(method)};
      document.querySelector('#bc-filters').requestSubmit();
    })()`);
    await check(`campaign results for ${population} ${search} ${method}`, "document.querySelector('.bc-record') && !document.querySelector('#bc-catalog-status').textContent.startsWith('Loading')");
    const key = await evaluate("document.querySelector('.bc-record').dataset.record");
    await click(`.bc-record[data-record="${key}"]`);
    await check(`open ${population} ${search} ${method}`, `location.search.includes("${key}") && document.querySelector('#bc-record-body:not([hidden])')`);
    return key;
  }
  await send("Emulation.setDeviceMetricsOverride", {width: 1512, height: 1000, deviceScaleFactor: 1, mobile: false});
  await open("studio_protocol_fixture");
  await go(`/?view=campaign-check#ticket=${ticket}`);
  await check("landing and signed-in archive link", "typeof state !== 'undefined' && state.connected && !document.querySelector('#bc-link').hidden");
  await evaluate("document.querySelector('#bench-explorer').open = true");
  await check("benchmark catalog", "document.querySelector('.bench-card[data-dataset=CountQA]')");
  await click(".bench-card[data-dataset=CountQA]");
  await check("benchmark selection", "document.querySelector('#bench-meta').innerText.includes('CountQA')");
  await evaluate("document.querySelector('#dataset-browser').open = true");
  await check("dataset row picker loads", "document.querySelector('#dataset-select option[value=CountQA]')");
  await evaluate(`(() => {
    const picker = document.querySelector('#dataset-browser');
    if (picker) picker.open = true;
    const dataset = document.querySelector('#dataset-select');
    if (dataset) { dataset.value = "CountQA"; dataset.dispatchEvent(new Event("change")); }
    document.querySelector('#dataset-row').value = "20";
    document.querySelector('#dataset-preview-form').requestSubmit();
  })()`);
  await check("benchmark row preview and image", "[...document.querySelectorAll('#dataset-preview img')].some(img => img.naturalWidth > 0)");
  await screenshot("01-benchmark", "#dataset-browser");

  await click("#bc-link");
  await check("campaign catalog navigation", "document.querySelector('.bc-record')");
  await evaluate(`document.querySelector('#bc-search').value = 'countqa_0016_q2'; document.querySelector('#bc-filters').requestSubmit()`);
  await check("search campaign records", "document.querySelector('#bc-records').innerText.includes('countqa_0016_q2')");
  const countqa = await record("development", "countqa_0016_q2", "B9");
  await view("plan");
  await check("conditional graph with speculative branch", "document.querySelectorAll('.bc-plan-action').length === 7");
  await click('.bc-plan-action[data-action="za"]');
  await check("conditional action inspection", "document.querySelector('#bc-action-detail').innerText.includes('Guard ruled out')");
  await screenshot("02-countqa-conditional-plan");
  await view("schedule");
  await evaluate(`const zoom = document.querySelector('[aria-label="Timeline zoom"]'); zoom.value = '2'; zoom.dispatchEvent(new Event('change'))`);
  await check("timeline zoom and scroll", "document.querySelector('.bc-svg-scroll').scrollWidth > document.querySelector('.bc-svg-scroll').clientWidth");
  await click("#bc-previous");
  await check("backward replay", "!document.querySelector('#bc-clock').textContent.includes('Recorded outcome')");
  await click("#bc-next");
  await check("forward replay", "document.querySelector('#bc-clock').textContent === 'Recorded outcome'");
  await click("#bc-play");
  await check("replay plays", "document.querySelector('#bc-play').textContent === 'Pause'");
  await click("#bc-play");
  await check("replay pauses", "document.querySelector('#bc-play').textContent === 'Play'");
  await evaluate(`const scrub = document.querySelector('#bc-scrub'); scrub.value = scrub.max; scrub.dispatchEvent(new Event('input'))`);
  await evaluate(`(() => {
    const create = URL.createObjectURL.bind(URL);
    URL.createObjectURL = (blob) => { window.studioExport = blob; return create(blob); };
  })()`);
  await click("#bc-panel button.quiet");
  await check("timeline export contains selectable SVG labels and trace provenance", `(await window.studioExport?.text())?.includes('<desc>') && (await window.studioExport?.text())?.includes('execution_traces/')`);
  await click("#bc-previous");
  await click("#bc-export-start");
  await click("#bc-export");
  await check("selected evidence export includes bounded replay events", `await (async () => {
    const exported = JSON.parse(await window.studioExport.text());
    const [start, end] = exported.range_s;
    return Number.isFinite(start) && Number.isFinite(end) && exported.scheduler_events.length > 0
      && exported.scheduler_events.every(event => event.time >= start && event.time <= end)
      && exported.outcome === null;
  })()`);
  await click("#bc-next");
  await view("budget");
  await check("budget and resource information", "document.querySelector('#bc-panel').innerText.includes('Committed credits') && document.querySelector('#bc-panel').innerText.includes('gpu_sam3')");
  await screenshot("03-countqa-budget");
  await view("compare");
  await check("six matched methods", "document.querySelectorAll('.bc-compare').length === 6");
  await screenshot("04-countqa-matched-comparison");

  await record("development", "136", "B9-EarlyCommit");
  await view("evidence");
  await check("archived input and reconstructed crop", "document.querySelector('.bc-pair') && [...document.querySelectorAll('.bc-pair img')].every(img => img.naturalWidth > 0)");
  await click(".bc-pair .bc-image-open");
  await check("image enlargement", "document.querySelector('#bc-image-dialog').open && document.querySelector('#bc-image-full').naturalWidth === 2250");
  await click("#bc-close-image");
  await screenshot("05-vstar-visual-evidence");

  await record("development", "among_group540_q1_2_3", "B9");
  await view("schedule");
  await evaluate(`(() => {
    const control = document.querySelector('[aria-label="Timeline zoom"]');
    control.value = '1'; control.dispatchEvent(new Event('change'));
  })()`);
  await check("root and accepted continuation", "document.querySelector('#bc-panel').innerText.includes('recorded root fingerprint') && document.querySelector('#bc-panel').innerText.includes('Current accepted continuation')");
  await screenshot("06-mindcube-schedule");
  await view("verification");
  await check("accepted and rejected elastic edits", "document.querySelector('.bc-accepted[data-decision=TRANSLATE]') && document.querySelector('.bc-rejected[data-decision=TRANSLATE]')");
  await evaluate(`[...document.querySelectorAll('.bc-rejected')].find(node => node.innerText.includes('INFORMATION_PROTECTION') || node.dataset.decision === "TRANSLATE").open = true`);
  await screenshot("07-mindcube-verification");

  await record("held-out", "recovery", "B9");
  await view("verification");
  await check("overrun recovery event", "document.querySelector('#bc-panel').innerText.includes('OVERRUN')");
  await screenshot("08-freak-recovery");

  await record("autonomous", "q57", "B9");
  await check("autonomous nonconditional BICAS activation", "document.querySelector('#bc-activation').innerText.includes('Nonconditional')");
  await check("agent trajectory is available", "document.querySelectorAll('.bc-events li').length > 2");
  await screenshot("09-erqa-agent-trajectory");
  await view("evidence");
  await check("original tool artifacts", "[...document.querySelectorAll('#bc-panel img')].some(img => img.naturalWidth > 0 && !img.alt.startsWith('Original'))");
  await screenshot("10-erqa-recorded-tool-artifacts");

  await record("elicited", "774", "B9");
  await view("plan");
  await check("elicited plan and eligibility", "document.querySelector('#bc-panel').innerText.includes('ELIGIBLE') && document.querySelector('.bc-plan-action')");
  await record("modeled", "", "B9");
  await check("modeled results visibly labeled", "document.querySelector('#bc-record-context').innerText.includes('Modeled')");
  await send("Emulation.setDeviceMetricsOverride", {width: 1152, height: 830, deviceScaleFactor: 1, mobile: false});
  await check("laptop layout remains within viewport", "document.documentElement.scrollWidth <= innerWidth + 1");
  await screenshot("11-modeled-laptop", "#bc-archive");
  await send("Page.reload", {ignoreCache: true});
  await check("refresh restores selected archived record", "document.querySelector('#bc-record-body:not([hidden])') && document.querySelector('#bc-record-context').innerText.includes('Modeled')");

  await go(`/?studio=campaign&record=${countqa}&benchmark=CountQA&search=countqa_0016_q2&panel=compare&against=B8%2CB9-EarlyCommit`);
  const selectedMethods = "[...document.querySelectorAll('.bc-compare')].map(node => node.dataset.method).join(',') === 'B9,B8,B9-EarlyCommit'";
  await check("demo link opens the selected matched methods", selectedMethods);
  await check("demo catalog selects the benchmark and question", "document.querySelector('#bc-dataset').value === 'CountQA' && document.querySelector('#bc-search').value === 'countqa_0016_q2'");
  await screenshot("12-demo-countqa-selected-methods");
  await send("Page.reload", {ignoreCache: true});
  await check("demo panel and method selection survive reload", selectedMethods);
  await go("/?studio=campaign&record=development.0.999999");
  await check("missing record is handled", "document.querySelector('#bc-record-status').textContent === 'Campaign record not found'");
  await finish("browser-campaign-checks.json", [/404.*development\.0\.999999/]);
}
