# Reproducing the final study

The source and evidence archives are complementary. Unpack the evidence
at the root of the source tree to restore the earlier continuation inputs.
The CPU evaluation requires the repository's Python environment and
matplotlib. The full Python regression suite additionally requires local
loopback for its in-process HTTP fixtures.

```bash
py=.venv/bin/python
out=outputs/parsec_vl/icaps2027-final-reproduction
prior=outputs/parsec_vl/icaps2027-continuation
export MPLCONFIGDIR=/tmp/parsec-final-mpl

bash scripts/run_icaps_final.sh --smoke "$out"
bash scripts/run_icaps_final.sh --pilot "$out"
bash scripts/run_icaps_final.sh --full "$out"
bash scripts/verify_icaps_final.sh "$out"
bash scripts/icaps_final_demo.sh "$out"
"$py" -m pytest -q
```

The full launcher runs the same pilot, freezes new evaluation before solving
it, and runs context-matched exact references, rollout, resource and
affordability ablations, wider workloads, a penalty sweep, robustness,
actual fixtures, Monte Carlo worker studies and prior conformance replay.
Resume by issuing the same command with the same output. A different
effective source, seed, selection or manifest requires a new directory.
Timing and deadline-driven choices may vary with CPU load.

## Individual commands

```bash
study() { .venv/bin/python scripts/parsec.py research final "$@"; }
selection="$out/pilot/selection.json"
study run --tier analytical --out "$out/analytical"
study run --tier pilot --out "$out/pilot"
study freeze --tier heldout --out "$out/heldout" --selection "$selection"
for tier in heldout stress robustness fixtures planning; do
    study run --tier "$tier" --out "$out/$tier" --selection "$selection"
    study verify "$out/$tier"
done
study historical "$prior/heldout" "$out/historical-conformance.json"
study monte-carlo "$out/monte-carlo.json"
"$py" scripts/icaps_final_e5.py "$out/category-a.json" --selection "$selection"
"$py" scripts/conditional_batch_audit.py "$out/heldout" "$out/batch-equivalence.json"
study report "$out"
"$py" scripts/package_icaps_final.py "$out" "$out/delivery"
(cd "$out/delivery" && sha256sum -c SHA256SUMS)
```

The research experiment uses four primary workload families, with a separate
prior replay, sensitivity and timing-information diagnostic. The verifier
checks ordered exact references, exact expectation policy improvement where
no deadline fired, lossless bound equivalence, checkpoint coverage, and
artifact hashes. Earlier continuations retain their own settings and files.

## Real tool study

The six plans use local sign images and cap the combined three-arm study at
72 tool dispatches with transport retries disabled. Validation checks the
graphs, declared actors, tool schemas, guards, input IDs, and verified pilot
settings. It does not contact the router. The optional actual experiment uses
outcomes from returned OCR and grounding evidence. No VLM is involved.

```bash
spec=docs/icaps2027/REAL_VISUAL_CONTINUATION.json
images="$prior/fixtures/fixture-images"
"$py" scripts/icaps_real_visual.py validate "$spec" --image-root "$images" \
    --max-calls 72 --policies legacy protected rollout \
    --rollout-selection "$selection" --out "$out/real-rollout-preflight.json"
```

With a separately authorized OCR, grounding and Zoom router, verify the
route and pool limits with its operator, then run the same manifest.

```bash
"$py" scripts/icaps_real_visual.py run "$spec" --image-root "$images" \
    --router-url "${TOOL_SERVER_URL:?Set the authorized router URL}" \
    --max-calls 72 --policies legacy protected rollout \
    --rollout-selection "$selection" --out "$out/real-rollout-results.json"
```

The current delivery ran the preflight. The real-tool execution remains
pending. Archive and review claims identify the local tool transports as
fixtures.
