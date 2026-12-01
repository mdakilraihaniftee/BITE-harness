# Reproducing the continuation

The evaluation is CPU-only. It uses Python 3.11 and the dependencies in
`pyproject.toml`. The fixtures run the actual scheduler, controller, ledger,
capabilities and memory implementation with local synthetic transports. The
source archive and its checksum are distributed separately from checkpoints.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test,server,eval]' ruff
export MPLCONFIGDIR=/tmp/parsec-continuation-matplotlib
bash scripts/run_icaps_continuation.sh --smoke
bash scripts/run_icaps_continuation.sh --pilot
bash scripts/run_icaps_continuation.sh --full
```

Reuse the same output root to resume an interrupted run. A changed manifest,
policy, settings file or fingerprinted source requires a fresh root. Raw records
have their own digests and run times. The verifier checks final coverage against
the manifest, validates exact and clairvoyant ordering where applicable, and
checks the stored artifact bytes. Use the archived previous run for the
historical mapping and planning experiments. It lives at
`outputs/parsec_vl/icaps2027/heldout-final` in the original workspace.

```bash
out=outputs/parsec_vl/icaps2027-continuation-reproduction
previous=outputs/parsec_vl/icaps2027/heldout-final
py=.venv/bin/python
bash scripts/verify_icaps_research.sh "$previous"
"$py" scripts/icaps_continuation_supplement.py historical --previous "$previous" --out "$out/historical-supplement.json"
"$py" scripts/icaps_continuation_supplement.py further --out "$out/further-supplement.json"
"$py" scripts/icaps_continuation_supplement.py planning --previous "$previous" --out "$out/planning-supplement.json"
"$py" scripts/icaps_continuation_diagnostics.py "$out" --out "$out/diagnostics-supplement.json"
"$py" -m pytest -q
"$py" -m ruff check --select E9,F63,F7,F82 openvlharness/parsec_vl openvlharness/multi_agent/budget.py openvlharness/multi_agent/obligations.py tests/parsec_vl/test_contingent.py scripts/icaps_continuation_supplement.py scripts/icaps_real_visual.py
bash scripts/icaps_continuation_demo.sh "$out"
```

The full test suite needs local loopback for HTTP fixture tests. The repo
requires no external tool endpoint or data download for this evaluation.
Fixture wall times, subprocess times and decision timings vary by machine.
Exact objectives, robust-completion counts and finite-model charge quantities
are deterministic. Figures can be rebuilt with the report command.

```bash
.venv/bin/python scripts/parsec.py research continuation report "$out"
.venv/bin/python scripts/parsec.py research continuation verify "$out/heldout"
.venv/bin/python scripts/package_icaps_continuation.py \
    --evidence "$out" --previous "$previous" --out "$out/delivery"
(cd "$out/delivery" && sha256sum -c SHA256SUMS)
```

## Rerunning the historical snapshot

```bash
repository="$PWD"
prior="$repository/outputs/parsec_vl/icaps2027"
historical="$repository/outputs/parsec_vl/icaps2027-continuation/starting-source.zip"
replay="$repository/outputs/parsec_vl/icaps2027-baseline-fresh"
baseline_dir="$(mktemp -d /tmp/parsec-icaps-v1-XXXXXX)"
unzip -q "$historical" -d "$baseline_dir"
"$repository/.venv/bin/python" "$baseline_dir/parsec-vl/scripts/parsec.py" \
    research run --tier pilot --manifest "$prior/pilot-final/manifest.json" --out "$replay/pilot"
"$repository/.venv/bin/python" "$baseline_dir/parsec-vl/scripts/parsec.py" \
    research run --tier full --manifest "$prior/heldout-final/manifest.json" \
    --selection "$prior/pilot-final/selection.json" --out "$replay/heldout"
bash scripts/verify_icaps_research.sh "$replay/heldout"
```

## Real-tool preflight and authorized execution

The six-plan manifest bounds execution to 72 tool dispatches across three
policies. Transport retries are disabled. Validation inspects only local
images, schemas, arguments, guards and dependencies. It makes zero requests.
All activation is based on actual OCR text or grounding detections if the plans
are run. It is a fixed-plan experiment with no VLM decisions.

```bash
py=.venv/bin/python
spec=docs/icaps2027/REAL_VISUAL_CONTINUATION.json
images="$out/fixtures/fixture-images"
"$py" scripts/icaps_real_visual.py validate "$spec" --image-root "$images" \
    --max-calls 72 --out "$out/real-visual-preflight.json"
```

Run the following only in a separately authorized service allocation with
verified backend routing and concurrency. Set `TOOL_SERVER_URL` to the
authorized OCR, grounding and Zoom router. Review simultaneous OCR and
grounding capacity with the service owner. The manifest assumes one slot per
named pool and three host workers.

```bash
"$py" scripts/icaps_real_visual.py run "$spec" --image-root "$images" \
    --router-url "${TOOL_SERVER_URL:?Set an authorized router base URL}" \
    --max-calls 72 --out "$out/real-visual-execution.json"
```

The workspace run performed the preflight. Neither GPU inference nor real tool
requests were part of the resulting evidence.
