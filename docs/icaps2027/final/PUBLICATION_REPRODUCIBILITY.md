# Reproducing the publication study

Unpack the source ZIP and the research evidence tarball. Extract the
tarball at the root of the source repository to restore prior manifests,
fixture inputs and checkpoints. Python 3.11 and the versioned dependencies
in the environment JSON were used. Install the editable project with
the provided extras on a new machine.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test,server,eval]' ruff
export MPLCONFIGDIR=/tmp/parsec-publication-mpl
out=outputs/parsec_vl/icaps2027-publication/final

bash scripts/run_icaps_publication.sh --smoke "$out"
bash scripts/run_icaps_publication.sh --full "$out"
bash scripts/run_icaps_publication.sh --verify "$out"
.venv/bin/python scripts/render_icaps_publication_tables.py "$out"
.venv/bin/python scripts/icaps_publication_demo.py "$out"
.venv/bin/python scripts/icaps_publication_state_audit.py "$out" "$out/state-equivalence.json"
.venv/bin/python -m pytest -q
```

The full launcher resumes compatible checkpoints. Run on a new path to
repeat computation. The historical supplement requires the archived
continuation and last-stand trees. Exact outcomes and action identities
should reproduce, but elapsed decision times and deadline fallbacks can
vary with CPU resources. Individual studies are runnable with the common
CLI. A development folder can be evaluated independently with the pilot
launcher and is intentionally distinct from the frozen output.

```bash
py=.venv/bin/python
study() { "$py" scripts/parsec.py research publication "$@"; }
dev=outputs/parsec_vl/icaps2027-publication/development-replay
next=outputs/parsec_vl/icaps2027-publication/fresh
bash scripts/run_icaps_publication.sh --pilot "$next" "$dev"
study freeze "$next" --development "$dev"
for tier in historical analytical development heldout larger generation timing robustness sensitivity production monte_carlo; do
  study run "$next" --tier "$tier"
  study verify "$next" --tier "$tier"
done
bash scripts/run_icaps_publication.sh --full "$next" "$dev"
```

The historical tier reruns the 96 roots with randomized arm order,
both prior 36-case stress cohorts, and all 41 earlier analytical cases.
The held-out tier includes generation, bound, continuation and timing
ablations at each root. The independent raw audit checks cohort sizes,
all 720 candidate/score repetitions, runtime closure, and cost totals.
Each tier records limits, source identity, manifest and per-case hashes,
scope and checkpoint timestamps.

## Source archive and complementary evidence

```bash
py=.venv/bin/python
out=outputs/parsec_vl/icaps2027-publication/final
"$py" scripts/package_icaps_publication.py "$out" "$out/delivery"
(cd "$out/delivery" && sha256sum -c SHA256SUMS)
bash scripts/reproduce_icaps_publication.sh "$out/delivery/source.zip" "$out"
```

Isolated reproduction installs the extracted archive with local dependencies,
checks parent and spawned process import identity, runs the smoke and
mathematical/rollout tests, restores verified complementary evidence,
regenerates the publication tables and figures and executes the advisor
demonstration. Use a fresh delivery folder to avoid overwriting archives.

## Bounded real-tool study

The manifests are for an actual authorized OCR, grounding and Zoom router.
The current evidence contains zero actual tool calls. Preflight validates
images, the contract and the exact selected policy. A cap below 72 rejects
this full workload before router contact. Start only under a separately
authorized allocation and verify legitimate endpoints and slot capacities.

```bash
py=.venv/bin/python
out=outputs/parsec_vl/icaps2027-publication/final
images=outputs/parsec_vl/icaps2027-continuation/fixtures/fixture-images
spec=docs/icaps2027/REAL_VISUAL_CONTINUATION.json
"$py" scripts/icaps_real_visual.py validate "$spec" --image-root "$images" --max-calls 72 \
  --policies legacy protected rollout --publication-selection "$out/preregistration.json" \
  --out "$out/real-tools/preflight-repeat.json"
"$py" scripts/icaps_publication_support.py "$out/real-tools" --artifact "$out/real-tools/preflight-repeat.json"
```

Under explicit service authorization, the execution command is

```bash
"$py" scripts/icaps_real_visual.py run "$spec" --image-root "$images" --max-calls 72 \
  --router-url "$TOOL_SERVER_URL" --policies legacy protected rollout \
  --publication-selection "$out/preregistration.json" --out "$out/real-tools/actual.json"
"$py" scripts/icaps_publication_support.py "$out/real-tools" --artifact "$out/real-tools/actual.json"
```

The analysis command reconciles physical charged calls against the executed
record and the cap and reports the disposition and evidence time for each
plan and policy. The preflight and analyzer were exercised. Transport
requests for the real visual workloads remain authorization-dependent.
