# Investigation Studio on PI

Use the `icaps_27` working tree in `/home/ai5377/BITE-harness` with the Studio changes applied.
The main working tree serves the interface and ordinary run workspace. The final experiment used
`icaps_27-b9` at `ac55de934d034a0e5a0491fc35410fb186875c59` inside
`outputs/b9-final-icaps-campaign/b9-checkout`. The archive and optional live BICAS-VL launcher
use that source identity. The ordinary e5 runner uses the runtime in the main working tree.

## Open the Studio

Use the existing `.venv` on PI. To install the Studio and the local benchmark loaders in a new environment:

```bash
cd /home/ai5377/BITE-harness
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[server,eval,test]'
```

Start the combined FastAPI server and static frontend in the foreground:

```bash
cd /home/ai5377/BITE-harness
STUDIO_HOST=127.0.0.1 STUDIO_PORT=8787 bash scripts/studio.sh
```

The script activates the environment and prints a single-use browser link. Use its entire URL, including
the fragment. Studio restores access on refresh in the authenticated browser. A different port can be
set with `STUDIO_PORT`. Add `--campaign-dir /path/to/b9-final-icaps-campaign` or set
`STUDIO_CAMPAIGN_DIR` if the campaign lives elsewhere. Use `STUDIO_RUNS_DIR` for a different historical
or live run directory. The selected server uses the same runs directory for streaming and replay.

Run the tunnel on your laptop with the PI SSH hostname or configured alias:

```bash
ssh -N -L 8787:127.0.0.1:8787 PI
```

Open the printed link at `http://127.0.0.1:8787/`. If you use a different local tunnel port,
replace the browser port and preserve the ticket fragment. Keep the PI listener on loopback.
For a new link from PI:

```bash
.venv/bin/python scripts/studio_ctl.py --runs-dir outputs/multi_agent url --port 8787
```

Known reference labels and scoring appear in evaluator sessions. The launch command and `studio_ctl.py url`
include evaluator access when the server has it enabled. Use `studio_ctl.py url --viewer-only` for a
viewer link. Dataset previews are always label-sealed.

## Open benchmark visualizations directly

`scripts/studio_bicas_demo.py` starts or reuses Investigation Studio and prints a sign-in link that
opens the recorded benchmark question and the selected panel. Run from `/home/ai5377/BITE-harness`.
These examples replay the campaign archive without model, tool, or GPU services.

```bash
# CountQA · conditional backup acquisitions and committed credits
.venv/bin/python scripts/studio_bicas_demo.py countqa --against B3 B6R B7 B8 B9-EarlyCommit

# FSC-147 · bird-counting plan under protected verified execution
.venv/bin/python scripts/studio_bicas_demo.py fsc147 --method B8 --view plan

# V* Bench · view EarlyCommit's crop and its region on the original image
.venv/bin/python scripts/studio_bicas_demo.py vstar --method B9-EarlyCommit --view evidence
.venv/bin/python scripts/studio_bicas_demo.py vstar --against B9

# FREAK-MCQ · inspect a held-out overrun and recovery or compare timing policies
.venv/bin/python scripts/studio_bicas_demo.py freak --view verification
.venv/bin/python scripts/studio_bicas_demo.py freak --against B9-EarlyCommit

# SparBench-Tiny · inspect the dynamic speculation timeline
.venv/bin/python scripts/studio_bicas_demo.py sparbench --method B7 --view schedule

# ERQA · open two recorded autonomous agent trajectories in separate tabs
.venv/bin/python scripts/studio_bicas_demo.py erqa --method B9 --view trajectory
.venv/bin/python scripts/studio_bicas_demo.py erqa --method B8 --view trajectory

# MMSI-Bench · inspect the elicited multi-image plan and its matched executions
.venv/bin/python scripts/studio_bicas_demo.py mmsi --view plan
.venv/bin/python scripts/studio_bicas_demo.py mmsi --against B3 B8 B9-EarlyCommit

# MindCube-Tiny · accepted and rejected edits in the physical trace
.venv/bin/python scripts/studio_bicas_demo.py mindcube --view verification

# MindCube-Tiny · compare the modeled elastic ablations at OP1, nominal durations, world 0
.venv/bin/python scripts/studio_bicas_demo.py mindcube-elastic \
  --against B8 B9-ReleaseOnly B9-AdvanceOnly B9-TranslateOnly
```

Use `--list` to see the presets or `--all` to print a link for each. Add `--open` on a machine with a
graphical browser. On PI, forward the port printed in the link and open the entire URL on your laptop.
If port 8787 is occupied, the launcher may select a different port. Use `--evaluator` to include
available reference answers and scores. Each sign-in link works once and the chosen view survives refresh.
Some modeled ablations retain outcome metrics only. Their comparison cards display when a timeline is
unavailable. The ERQA links open individual trajectories because the agents can declare different plans.

## Inspect evidence offline

Choose **BICAS-VL evidence** in the header. Pick an evaluation setting and filter by benchmark, method
or question ID. **Qualitative cases** identifies the cases with frozen manuscript provenance when retained.
The archive works without model, GPU or tool servers. It uses the unpacked campaign directory and reads
an individual native/held-out trace from the compact ZIP if its local execution trace is absent.
Dataset images come from the local dataset projection after checking the row and revision, or from the
archived Studio artifact registry. A few fixed-argument zooms can be reconstructed at original
resolution, with a source-region overlay and a reconstruction label.

- **Conditional plan** shows physical dependencies, observation guards and speculation permissions. Select an action to see its observed state, tool arguments, declared charges, and available scheduling records.
- **Timeline** uses the recorded investigation clock, with resource lanes and separate evidence-release and deadline markers. Use the event menu, zoom or replay controls to inspect a decision. **Verification** gives the accepted and rejected continuation edits and available recovery events.
- **Matched comparison** stays within one archived setting and matches on plan, operating point, budget and deadline. Native matches also check revision, resource configuration, perturbation, model/tool fingerprints, and other recorded controls.
- **Visual evidence** opens stored images and deterministic reconstructions at full resolution. For an autonomous trajectory, open a tool event in **Agent trajectory** and choose **Inspect visual evidence** to see its source and returned artifacts together.
- Use **Export plan SVG**, **Export timeline SVG**, or the matched SVG export for selectable text. To export a segment, select its first event, click **Set export start**, select its last event, and export the timeline SVG or evidence JSON. JSON contains record and trace provenance and artifact identifiers. The image dialog can save each image separately.

The native archive often records a root witness fingerprint and aggregate expected endpoints. Studio
recovers root start rows when a first continuation receipt allows a reconstruction that matches the
frozen fingerprint. Other roots show the recorded summary and an explicit unavailable start table.
An archived **accepted continuation** row table is relative to the protected scheduling origin.
Physical tool intervals and the evidence deadline use the investigation clock. Modeled conditions and
the live-executor shadow with modeled tools are labeled separately. Missing artifacts, unsupported
certificate fields and unrecorded results remain unavailable.

## Run a local investigation

For a CPU-only streamed fixture, with Studio already running:

```bash
cd /home/ai5377/BITE-harness
source scripts/env.sh
STUDIO_PORT=8787 STUDIO_OPEN_BROWSER=0 bash scripts/run_studio_demo.sh studio_cpu_check
```

For a prepared visual benchmark row, **Dataset tasks** prints the ordinary runner command. Verify
the selected model and tool endpoints for the profile on PI. The qualified local stack is documented in
[Models and local configuration](models.md). The ordinary runner's preflight works without services:

```bash
bash scripts/run_studio_dataset_task.sh CountQA 20 --inspect-only
```

The verified campaign runner uses the isolated native checkout, frozen duration envelope, and frozen
agent configuration. It writes a fresh run under the Studio runs directory. Follow the existing PI
service and hardware setup in the campaign's `reports/B9_OPERATOR_INSTRUCTIONS.md` and
`agents/README.md`. Use a prepared local runtime with the qualified model and physical tool services,
the native duration-profile dependencies, and its matching hardware receipt in
`PARSEC_SPORC_HARDWARE`. The archive needs none of these services.

```bash
STUDIO_PORT=8787 STUDIO_OPEN_BROWSER=0 \
  bash scripts/run_studio_dataset_task.sh CountQA 20 ui_countqa_bicas_smoke --bicas-vl --inspect-only
STUDIO_PORT=8787 STUDIO_OPEN_BROWSER=0 \
  bash scripts/run_studio_dataset_task.sh CountQA 20 ui_countqa_bicas_smoke --bicas-vl
```

Open the new run in the original **Run workspace**. **Verified scheduling episodes** appears when
the frozen adapter emits a completed episode. Live agent messages, tool results, and evidence continue
to stream through the existing Studio event stream. A model may never declare an eligible plan.
The qualitative archive includes the actual nonconditional ERQA activation and recorded fallbacks.

## Run the same benchmark example with different methods

Run these commands from `/home/ai5377/BITE-harness`. The fixed-plan runner accepts a
stable **question ID**. The Studio dataset runner accepts a zero-based **row position**.

```bash
# Counting and conditional backup acquisition. Compare all six primary policies.
.venv/bin/python scripts/run_bicas_plan_example.py CountQA countqa_0016_q2 --point OP1

# Fine-grained inspection. Compare commitment timing with the same plan and constraints.
.venv/bin/python scripts/run_bicas_plan_example.py VStarBench 136 --point OP1 \
  --methods B9 B9-EarlyCommit

# Multi-view spatial reasoning. Compare the elastic component ablations at half-envelope stress.
.venv/bin/python scripts/run_bicas_plan_example.py MindCubeBench_tiny_raw_qa among_group540_q1_2_3 \
  --point OP1 --condition s0.50 --methods B8 B9-ReleaseOnly B9-AdvanceOnly B9-TranslateOnly B9

# Multi-image reasoning with the archived agent-generated plan.
.venv/bin/python scripts/run_bicas_plan_example.py MMSIBench_wo_circular 774 \
  --setting elicited --point OP2 --methods B3 B8 B9 B9-EarlyCommit

# Stress a held-out fine-grained plan at 125% of the duration envelope.
.venv/bin/python scripts/run_bicas_plan_example.py FREAK_MCQ 767 \
  --setting held-out --point OP2 --condition env1.25 --methods B8 B9 B9-EarlyCommit
```

The modeled commands run on CPU using the frozen plan, budget, deadline, resource capacities,
and duration vectors. By default they run every declared world at nominal durations (`s0.00`).
Use `--world 0` to run one world, `--inspect-only` to see the inputs, or `--list` to find
other question IDs. The terminal prints evidence readiness, committed credits, and joint
scheduling success. Each execution writes a JSON trace with dispatches and scheduling decisions
plus a shared `receipt.json` under a fresh `outputs/bicas-examples/` subdirectory. `--out` selects
a different fresh directory.

The development inventory has examples for all eight benchmarks.

| Dataset ID | Question ID | Row |
| --- | --- | ---: |
| `CountQA` | `countqa_0016_q2` | 20 |
| `FSC147_val` | `236` | 236 |
| `VStarBench` | `136` | 136 |
| `FREAK_MCQ` | `723` | 723 |
| `SparBench_tiny` | `150` | 150 |
| `ERQA` | `246` | 246 |
| `MMSIBench_wo_circular` | `462` | 462 |
| `MindCubeBench_tiny_raw_qa` | `among_group540_q1_2_3` | 579 |

| Method | Declared-plan policy |
| --- | --- |
| `B3` | Ready-action |
| `B6R` | Protected-greedy |
| `B7` | Dynamic speculation |
| `B8` | Protected verified execution |
| `B9-EarlyCommit` | Matched early commitment with elastic execution |
| `B9` | BICAS-VL |

With the qualified visual-tool services running, add `--live-tools` to a fixed-plan command
using physical arms. This command runs CountQA with `B8`, `B9`, and `B9-EarlyCommit`.

```bash
source scripts/env.sh
python scripts/run_bicas_plan_example.py CountQA countqa_0016_q2 --point OP1 \
  --live-tools --methods B8 B9 B9-EarlyCommit
```

Each physical invocation observes its own tool outcomes and durations and stops at evidence
collection. To view the original campaign comparisons in Studio, select **BICAS-VL evidence**
and search for the question ID. The new fixed-plan examples are saved as JSON traces.

### Run fresh autonomous trajectories in Studio

Use the qualified, running model and tool services on PI. For a qualified replica, point
`PARSEC_ENV_OVERRIDE` at its profile and `PARSEC_SPORC_HARDWARE` at its matching hardware
receipt. The commands below use the original PI deployment with Replica A already running.

```bash
campaign="$PWD/outputs/b9-final-icaps-campaign"
export PARSEC_ENV_OVERRIDE="$campaign/b9-checkout/configs/parsec_vl/experiments/replicas/replica_a.env"
export PARSEC_SPORC_HARDWARE="$campaign/native/receipts/pi-hardware.json"
export STUDIO_OPEN_BROWSER=0

# Inspect the question and local images without model or tool calls.
bash scripts/run_studio_dataset_task.sh ERQA 378 --autonomous-method B9 --inspect-only

# Run the same ERQA question through multiple autonomous methods, one at a time.
for method in B3 B7 B8 B9 B9-EarlyCommit; do
  bash scripts/run_studio_dataset_task.sh ERQA 378 --autonomous-method "$method" || break
done

# Other task types. Change the method to select a different arm.
bash scripts/run_studio_dataset_task.sh CountQA 20 --autonomous-method B9
bash scripts/run_studio_dataset_task.sh VStarBench 136 --autonomous-method B9-EarlyCommit
bash scripts/run_studio_dataset_task.sh MMSIBench_wo_circular 774 --autonomous-method B8
```

Each launch prints its authenticated Studio link. Autonomous `B3` uses the e3 plan tool and
`B7` uses the Phase-4 executor. The verified `B8`, `B9`, and `B9-EarlyCommit` arms activate
when an agent declares an eligible plan. Each fresh trajectory can produce a different plan.
`--autonomous-method B1` runs the original single-agent baseline and saves its JSON trajectory
to disk. `--bicas-vl` remains the shortcut for autonomous `B9`.

## Architecture and verification

`scripts/studio.sh` runs `openvlharness.studio.server`. The API serves the static Studio entry
point, authenticated run snapshots, SSE, artifacts, dataset previews and campaign pages.
`campaign.py` adapts native result arrays, indexed modeled/agentic JSONL records, run artifact
registries and frozen plans. The server forces authenticated access on all evidence endpoints.
Studio's existing local launcher starts or attaches to a compatible server; the browser has no
general command execution endpoint.

```bash
source scripts/env.sh
python -m pytest -q tests/studio
node --test tests/studio/js/campaign_state.test.cjs
```

For Chrome verification, start a loopback Studio with your own `STUDIO_VIEWER_TOKEN` and optional
`STUDIO_EVALUATOR_TOKEN` set in both shells. Run the browser checks with that same environment.
Chrome and Node 22+ are required.

```bash
node scripts/studio_browser_check.mjs --base http://127.0.0.1:8787 --campaign yes --out outputs/studio-bicas-verification
node scripts/studio_browser_check.mjs --base http://127.0.0.1:8787 --out outputs/studio-browser-verification
```
