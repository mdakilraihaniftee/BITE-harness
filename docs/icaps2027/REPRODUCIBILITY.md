# CPU reproduction and research artifact guide

Run the commands from the repository root with Python 3.11, the normal PARSEC
dependencies, and the test and server extras available. Figures use Matplotlib.
The recorded environment reported 64 accessible CPUs. The primary experiment
uses sequential CPU evaluation and requires no model endpoint, GPU, paid
credential, dataset preparation, or internet connection. The historical
appendices can be recreated from the historical files if available.

## Advisor demonstration

```bash
.venv/bin/python scripts/parsec.py research run --tier smoke
```

The demonstration probes two mutually exclusive continuations under a shared
nonrenewable cap. Operation 0 is the probe, operation 1 is A1, and operation 3
is B1. The fixed-width and projected legacy screens start A1 and complete
with probability 0.5. The selected policy starts B1 and matches the exact
online objective of 4,000 ms. The clairvoyant bound of 3,375 ms is reported
separately. It uses future information that the online selector lacks.

## Independent validation, pilot and frozen release

```bash
out=outputs/parsec_vl/icaps2027/reproduction
.venv/bin/python scripts/parsec.py research run --tier pilot --out "$out/pilot"
.venv/bin/python scripts/parsec.py research freeze --out "$out/heldout-manifest.json"
.venv/bin/python scripts/parsec.py research run --tier full \
  --manifest "$out/heldout-manifest.json" --selection "$out/pilot/selection.json" \
  --out "$out/heldout"
bash scripts/verify_icaps_research.sh "$out/heldout"
```

Use a fresh directory for a new study. A full run requires the selection record
from development and checks the source fingerprint. Default split seeds are
1701 and 11127. The independent enumerator is also run before the first
checkpoint is saved. All 80 frozen cases were solved within the default
10-second and 100,000-state per-instance limits. Check
`figures/summary.json` or individual `raw/*.json` for status. An instance
recorded as `LIMIT` has no published optimum.

Run the same full command with `--resume` and the same directory, source,
manifest, and selection to verify and reuse recorded checkpoints. It rejects
a changed configuration or hash. Solver-limit results are valid completed
records of the attempt. To retry with a new limit, select a fresh output
directory and record the change in the experimental protocol. Filenames
including `.failure-` preserve a thrown error. Measured wall times vary on
independent executions. Known-model objectives are rational expectations.

## Artifact regeneration and runtime checks

```bash
MPLCONFIGDIR=/tmp/parsec-icaps-mpl .venv/bin/python scripts/parsec.py research figures \
  --run outputs/parsec_vl/icaps2027/heldout-final \
  --out outputs/parsec_vl/icaps2027/regenerated-figures

.venv/bin/python scripts/parsec.py research fixtures \
  --out outputs/parsec_vl/icaps2027/reproduced-fixtures
.venv/bin/python scripts/icaps_research_stress.py \
  --out outputs/parsec_vl/icaps2027/reproduced-stress
```

The fixture command runs 18 interleaved, scripted visual investigations with
local tool transports and separately measures two actual controller replays
on matched finite fallback cases. It neither launches an external service
nor times the new policy in production. The stress release limits exact
search to 3,000 states or one second. It compares implementable policies even
when no optimum is available.

The retained offline suite can be run with
`.venv/bin/python -m pytest -q`. Its loopback HTTP tests need a local socket.
The targeted research verifier checks the original scheduling, budget, and
speculation tests plus reference validity and the raw hashes.

## Delivered files

| Artifact | Workspace location |
|---|---|
| Baseline source | `outputs/parsec_vl/icaps2027/baseline-17fcdb1.tar.gz` |
| Source and data archives | `outputs/parsec_vl/icaps2027/delivery/` |
| Exact development and selected policy | `outputs/parsec_vl/icaps2027/pilot-final/selection.json` |
| Frozen instances | `outputs/parsec_vl/icaps2027/frozen-manifest.json` |
| Results and provenance | `outputs/parsec_vl/icaps2027/heldout-final/` |
| Figures, CSV, LaTeX and claim audit | `outputs/parsec_vl/icaps2027/heldout-final/figures/` |
| Fixture and stress records | `outputs/parsec_vl/icaps2027/{fixtures-final,stress-final}/` |
| Verification output | `outputs/parsec_vl/icaps2027/{verification.log,full-tests.log}` |

Verify delivery checksums within the delivery directory using
`sha256sum -c SHA256SUMS`. The source ZIP excludes local configuration,
credentials, prepared benchmark data, virtual environments, and service
logs. The evidence archive contains the new offline artifacts and derived
historical provenance. It is an internal reproducibility package. The
authors should review a separate anonymized export before submitting.

## Research question to evidence

| Question | Recorded evidence | Boundaries |
|---|---|---|
| Is the current E5 selector near optimum? | Production-matched slice in the frozen results | Fixed lead, one fallback, one actor, discrete fixed service durations |
| Does dispatch threaten later obligations? | Diagnostic, robust completion, and budget-frontier artifacts | Full conditional graph and the declared legacy screen projection |
| Does scenario credit help? | Matched summed-reservation comparison and policy ablations | Finite costs and valid included artifacts |
| Does decision computation pay? | Fixed-lead root timing, heuristic and rollout-count arms and modeled delay sensitivity | Blocking root, no new process-pool or overlap calibration |
| Is the policy robust to priors? | Reverse-outcome and shortened-lead comparisons | Known hard caps and common external scenarios |
| Does this transfer to visual execution? | Scripted sign fixtures and the historical evaluation | New policy was not evaluated against real service behavior |

For a human-authored paper, use the formal model and scope first, then the
matched production finding and the starvation counterexample. Present the
held-out completion experiment and the negative result against best fixed.
Keep the historical scaling benchmark and visual-engineering context in
supplementary material. The ICAPS and AAAI guidance is linked from the
[literature audit](LITERATURE.md).
