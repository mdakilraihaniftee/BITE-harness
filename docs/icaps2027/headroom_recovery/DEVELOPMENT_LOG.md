# Headroom and recovery development log

This log is prospective from 2026-11-30 14:31 local time. Entries are written while the work
happens. Earlier history is only referenced, never reconstructed as new activity.
Source identities are SHA-256 fingerprints listed in the run's `source_identity.json`
or quoted per entry. Run directory: `outputs/parsec_vl/icaps2027-headroom/run-20261130/`.

---

## A-0 — Preservation and archive verification

- **Hypothesis:** the archived publication delivery remains intact and reproducible from raw records.
- **Starting limitation:** previous acceptance ledger mixed artifact checks with scientific checks.
- **Source identity:** working tree at `17fcdb1` plus uncommitted changes. Snapshot in `stage0/`
  (`working-tree.diff`, `untracked-source.tar.gz`, `SHA256SUMS`). All 154 preregistered source
  fingerprints of the publication study still match.
- **Configuration:** `bash scripts/run_icaps_publication.sh --verify outputs/parsec_vl/icaps2027-publication/final`.
- **Result:** all 12 tiers verified; preregistration hash OK; 18 claims verified; 5 delivery checksums OK.
  Log: `stage0/publication-verify.log`.
- **Recomputed from raw records** (independent script, not the report aggregation): 71.45 ms mean
  operational improvement, 74/166/0; serialized 64.03 ms mean, −1.96 ms median, 67 wins/173 losses;
  166 ties→losses and 7 wins→losses (95.95% of losses from ties); serialized decision cost 0.306 ms
  (base) vs 7.728 ms (selected); instance-level hindsight 66.98 ms (+2.95 ms, 0.063%); concentration
  68.43/93.07/99.98%; exact-solved gaps 117/103/101/131 of 133; 126-case clairvoyant gap 217.61 ms, 5.81%.
- **Decision:** retain archive as the immutable historical baseline.

## A-1 — Valid lower bounds (development only)

- **Hypothesis:** per-world clairvoyant solves with an analytic per-world fallback can give a valid lower
  bound on every instance. The archived all-or-nothing clairvoyant bound covered only 127/240.
  A root-shared partial-information relaxation can tighten it on small graphs.
- **Mechanism:** `research/headroom.py`. The analytic per-world bound (critical path, pool workload,
  worker workload, union charge) is implemented independently of the rollout bounds.
- **Development population:** 60 archived development instances. Extended exact limits 1M states / 60 s.
  Clairvoyant world limits 400k / 20 s.
- **Correctness:** zero violations of L ≤ V* for analytic, clairvoyant, root-shared and private bounds
  on every development case with a solved adopted optimum. 37 unit tests pass (`tests/parsec_vl/test_headroom.py`),
  including agreement with the independent exhaustive enumerator and a hand-computed analytic witness.
- **Tractability:** adopted exact coverage rose from 32 (archived limits) to 49/60. Clairvoyant worlds
  hit limits on 7/30 worlds at 8 operations and 27/30 at 10. The root-shared bound completed on
  11/12 eight-operation and 1/12 ten-operation cases.
- **Decision:** retain. For held-out: raise clairvoyant world limits to 3M / 120 s and exact extended
  limits to 3M / 180 s, and give root-shared world solves 400k / 20 s with a 300 s budget per instance.

## A-2 — Stronger offline policies (development only)

- **Hypothesis:** the 45 ms anytime deadline may hide achievable improvements. A generously bounded
  one-step rollout and a nonanticipative two-step rollout (one-step rollout as base) can reveal them.
- **Development population:** 60 development instances; one-step decision cap 30 s; evaluation
  200k states / 900 s.
- **Result:** all 60 evaluated with zero one-step deadlines; each instance took < 1 s.
  Two-step improved on the selected policy on several 8–10-operation cases. For example,
  dev-009 went 5187.8 → 5104.5 (= adopted optimum), dev-017 4545.0 → 4355.2 (optimum 4330.7)
  and dev-036 6543.7 → 6372.0.
- **Interpretation:** the selected one-step policy is not always the best achievable. Two-step
  rollout is cheap enough offline to serve as an achievable-headroom probe.
- **Decision:** retain two-step on the primary population. Tractability on larger graphs is piloted
  on freshly generated stress-generator instances (seed 424242), not on the evaluation population.

## A-3 — Information closure (§69)

- **Hypothesis:** both contracts prevent declared rows that omit a required observation.
- **Result:** the abstract model places every unconditional probe in every row, and the production
  `_validate` derives rows including every probe while rejecting guards on non-probes, guarded probes,
  missing outcomes and open dependencies. The raw `BudgetManager.begin_tool_contract` accepts rows that
  omit the observation. It is an affordability primitive only and is documented as such. 9 tests in
  `tests/parsec_vl/test_information_closure.py`.
- **Decision:** no code change required; documented boundary.

## A-4 — Common proposal admission dataset (smoke on development)

- **Mechanism:** `research/admission.py`. Every rule classifies identical (state, batch) proposals.
  The INTENT-style γ rule multiplies projected remaining cost, including the proposed action, never sunk spend.
- **Smoke:** first six development instances behave as expected. γ ≥ 1.5 rejects many affordable
  proposals; γ ≤ 1 and the expected rule admit unaffordable ones on tight instances
  (dev-004 completes 1/3 worlds).
- **Bug found and fixed before any evaluation:** proposal sampling seeded with Python `hash()`, which
  is randomized per process. Replaced by CRC32 of `instance:state`.

## A-5 — Protocol freeze and development γ selection

- **Freeze:** `analysis_protocol.json` SHA-256 `354c86eb802306c91b638da73cc335530028ad0c4551c9a53418d0e76dc36912`,
  frozen before any held-out or larger Track A measurement. Larger-workload limits came from a fresh
  stress-generator pilot (seed 424242): two-step rollout is tractable (≤ 90 s per instance), and every
  clairvoyant world hit 3M states / 120 s. Larger instances therefore use 400k / 20 s clairvoyant
  attempts with the analytic fallback.
- **GPU note (user instruction, 2026-11-30):** GPU use is restricted to devices 1–3; GPU 0 is left for
  another user. Track A tiers are CPU-only.
- **Development admission (601 observable states, 2071 common proposals, 60 instances):**
  - γ ≤ 0.75, `hard` and `ready` admit 300–305 unaffordable proposals.
  - `expected` and γ = 1 admit 135.
  - γ = 1.5 admits 9 unsafe and rejects 1227 affordable proposals.
  - γ = 3 admits 0 unsafe but rejects 1721 of 1766 affordable proposals.
  - `summed` admits 0 unsafe and rejects 319 affordable proposals.
- **Prespecified selection:** the smallest γ with zero unsafe development admissions is **γ = 3**.
  The complete frontier is reported regardless.
- **Trajectory observation:** under a fixed greedy ranking, `summed` reaches a slightly better mean
  objective than exact admission on the common completed set (−12.7 ms-eq). Admission restrictions can
  incidentally improve a myopic ranking, so trajectory objectives do not isolate admission permissiveness.
- **Note:** exact scenario-wise admission is the ground truth by definition. Its zero error rate is
  tautological; the informative quantities are the other rules' unsafe admissions and affordable rejections.

---

# Track D (started while Track A tiers compute; separate modules, no Track A source touched)

## D-0 — Literature and novelty gate (before implementation)

- Method cards: `LITERATURE_METHOD_CARDS.md` (subagent-assisted review, access status recorded per paper).
- INTENT γ semantics verified from §3.3 / Algorithm 3: admit iff Cost(a_t) ≤ B_t and γ·Σ c̃_k ≤ B_t; γ = 0.5 in experiments.
- Novelty classification before development: **(3) computational specialization at best**. The certificate
  is a strong contingent plan (Bertoli et al.); safe-set admission is standard viability/supervisory
  control; restriction after observation is immediate; hardness follows from Kolisch & Drexl and
  Büsing et al. The classification drops to (5), empirical only, if reuse/repair does not beat a competent
  memoised AND-OR baseline. Overlap with plan repair in FOND planning and multistage recoverable
  robustness is UNRESOLVED (not searched).

## D-1 — Formal model, exact viability and the mandatory witness

- `research/recovery.py`: alternative routes, OR-prerequisites, paid failures, global and actor budgets.
  Exact memoised AND-OR viability with certificate extraction. Independent bottom-up bitmask enumerator.
  Independent certificate verifier (coverage, nonanticipative navigation with node-support check,
  prerequisites, budgets, terminal satisfaction, progress).
- §94 witness: per-world FEASIBLE, exact INFEASIBLE, enumerator False. Budget 3 restores viability and
  the certificate verifies.
- `research/recovery_witnesses.py`: 30 analytical witnesses and 10 certificate-defect witnesses. One hand
  label (`progressive-or`) was wrong. I had written FEASIBLE; solver and enumerator both say INFEASIBLE,
  and a recheck confirmed a three-world §94 variant. Label corrected and recorded. All defects are rejected
  for the intended reason.
- 122 tests pass (`tests/parsec_vl/test_recovery.py`).

## D-2 — Feasibility bottleneck (development attempt 2, preliminary)

- Exact viability is sub-millisecond to tens of milliseconds up to ~17 operations and 6 worlds
  (feasible roots stop at the first witness). Proving infeasibility costs more
  (multi_coord 17 ops: 39 ms, 1491 states). Larger profiles are still running.
- **Implication:** at tool-call time scales (hundreds of ms), generic exact viability is not a material
  bottleneck in this size range. Certificate reuse can only matter computationally at larger sizes or
  much higher query rates.

## D-3 — Certificate reuse without repair, and baselines (development pilot, 24 instances × 2 sequences, 313 identical queries)

- Exact label time 0.11 ms mean; persistent-memo incremental 0.085 ms; certificate reuse 0.030 ms;
  reuse+repair 0.114 ms.
- Reuse: 0 false-safe, rejects 17/139 viable proposals (12%). Repair: identical to exact labels.
  Fixed-route reservation: 6 false-safe and 29 viable rejected. Conservative union: 0 false-safe,
  126/139 viable rejected. Hard cap: 89 false-safe. Per-world relaxation: no false-safe on this
  generator (the tension is rare), but false-safe on a constructed witness (test).
- **Baseline correction:** the fixed-route prerequisite closure initially picked the first satisfiable
  prerequisite alternative even when another alternative was already inside the committed route. That
  made it needlessly conservative. It now prefers an already-committed alternative, then the cheapest.
  The fix was made before any confirmatory run.

## D-4 — Opportunity gate (development attempt 1; 60 development instances, 54 root-viable)

- **Regime:** single worker, sequential execution. Objective is Σ(duration + 250·cost) over executed operations,
  so both terms are additive. Exact robust nonanticipative optimum by expectimin over (paid, support),
  restricted to viability-preserving actions.
- **Results (mean relative regret vs exact robust optimum):**
  - protected greedy (cheapest / fastest / combined): 43.1% / 31.6% / 29.9%; optimal on only 16–18 of 54;
  - best robust policy restricted to precommitted cheapest routes: no robust policy exists on 20/54, 9.9% on the rest;
  - one-step rollout over combined greedy: 5.7% (39/54 optimal);
  - two-step rollout: 0.74% (50/54 optimal).
- **Interpretation:** alternative fulfillment creates real decision opportunity relative to cheap route heuristics
  and fixed route commitment. A standard generic rollout under an exact viability shield recovers almost all of it.
  The opportunity therefore does not by itself motivate a new algorithm.

## D-5 — Development admission comparison (60 instances × 3 sequences = 1100 identical queries)

- False-safe admissions: hard 411, fixed-route 53 (16 instances), per-world relaxation 4 (3 instances),
  conservative 0, reuse 0, repair 0, incremental 0.
- Viable proposals rejected (of 418): conservative 392, fixed-route 99, reuse 67 (16%), repair 0, incremental 0.
- Mean per-query time: fresh 0.205 ms, incremental (persistent memo) 0.140 ms, reuse 0.049 ms,
  repair 0.270 ms. Repair is **slower** than both fresh and incremental solving on average.
- D1 protected revelation: 44 certified, all verified and viable (0 unsound); 10 NOT_APPLICABLE.
- **Decision:** reuse-only is sound and the fastest, but it costs 16% of viable proposals. Bounded branch
  repair does not beat a generic persistent-memo AND-OR solver. The computational-advantage hypothesis is
  **not supported** at development sizes (≤ 12 operations). It is retained for the stress profile only, to
  look for a regime where generic solving becomes expensive.
- **Generator change:** when exact single-world minimum-cost search hits its limit (seen at ~20 operations),
  the budget is now set from a greedy upper bound instead of resampling, and the instance name is suffixed
  `-ub`. Development instances were unaffected (no fallback triggered).

## D-6 — Hybrid: verified reuse first, generic incremental fallback (development rerun, run-20261130-dev2)

- **Hypothesis:** a verified-restriction fast path in front of a persistent-memo exact solver keeps exact
  labels while reducing computation.
- **Result (1100 identical queries):** labels identical to exact (0 false-safe, 0 viable rejected). Mean
  query 0.117 ms vs 0.121 ms for incremental alone (−3%); median 0.040 vs 0.020 ms (worse).
  Sequence totals 0.80 vs 0.82 ms.
- **Diagnosis:** at these sizes the generic transposition table already answers most repeated subproblems
  in microseconds. Verification plus restriction costs about as much as a memo lookup, so the fast path
  saves nothing material (category: generic solver equivalence / insufficient computational opportunity).
- **Decision:** reject the certificate fast path, and bounded branch repair (D-5), as computational
  contributions at development sizes. Per §134 the simpler method is preferred: an exact nonanticipative
  viability shield implemented with the generic persistent-memo AND-OR solver. The stress profile is
  retained to check whether a size regime exists where this conclusion changes.

## D-7 — Preregistration freeze, held-out confirmation and scaling (recorded after execution)

- **Preregistration:** `outputs/parsec_vl/icaps2027-recovery/run-20261130/preregistration.json`
  (SHA-256 `e3bc2ba773649a180e46f1a66f1b105afc9e5f4f111baf0fff0e860bc4770d8f`). Written before the held-out
  tier ran. The selected method is the generic persistent-memo exact shield. H-D3 (computational advantage)
  was predicted negative.
- **Held-out (120 instances, seed 90127; 2202 identical queries):**
  - H-D1 supported: false-safe admissions — hard 752 (93 instances), fixed-route 84 (21), per-world 1 (1);
    exact shield, reuse, repair and hybrid 0.
  - H-D2 supported: reuse rejects 134/896 viable proposals (15.0%); conservative rejects 822/896 (91.7%).
  - H-D3 negative, as predicted: hybrid 0.110 ms vs incremental 0.116 ms mean (−5%, threshold 25%);
    repair 0.191 ms (slower).
  - H-D4 supported: combined greedy 36.8% mean regret (median 18.8%); two-step rollout 0.36% (103/107 optimal);
    fixed routes admit no robust policy on 30/107.
  - H-D5 supported: D1 certified 90 (0 unsound); NOT_APPLICABLE 20.
- **Scaling profile (48 instances, 9–22 operations; development-scale, not confirmatory):**
  - exact root viability grows from about 1 ms to 2.5 s at 21–22 operations; 1 LIMIT at 5 s;
  - per-query: fresh 2.14 ms, incremental 1.56 ms, hybrid 1.53 ms, repair 2.89 ms, reuse 0.047 ms;
  - reuse rejects 45/160 viable (28%); 0 false-safe for every exact-based method.
- **Interpretation:** the only computational lever is a permissiveness-for-speed trade (reuse-only),
  not a dominating method. Track D supports an empirical characterization, not a differentiated
  algorithm. D3 is deferred: its prerequisite, a differentiated D2 method, was not established.

---

# Track A execution results (recorded after the frozen protocol runs)

## A-6 — Bounds, offline policies, admission and model error (all frozen tiers)

- **Execution:** every tier completed and verified (`parsec.py research headroom verify`). Zero solver
  failures, zero bound violations, zero infeasible upper-bound policies. The independent audit
  (`scripts/audit_icaps_headroom.py`) reproduced every principal number: 42 checks, 0 discrepancies.
- **Exact coverage:** extended search raised adopted-exact coverage on the primary population from 133 to
  220/240 (archived 133 plus new solves at 6–10 operations). On the larger population no adopted or
  clairvoyant world solve completed within limits, so L is analytic on all 60.
- **Primary population (240), protected base:** 157 EXACTLY CERTIFIED, 23 NEAR-OPTIMAL, 57 IMPROVEMENT
  DEMONSTRATED, 3 REFERENCE LIMIT REACHED, 0 REFERENCE TOO LOOSE. By size (certified/48): 4 ops 47,
  5 ops 47, 6 ops 38, 8 ops 32, 10 ops 16.
- **Selected rollout:** 223/240 certified.
- **Means:** achievable headroom of base 82.7 ms-eq (1.31%); certified upper 96.6 ms-eq (1.56%).
- **Offline policies:** generous one-step equals the selected anytime policy on all 240, so the 45 ms deadline
  hides nothing there. Two-step improves the selected policy on 26/240 (mean 10.9 ms-eq; max 681.5).
- **Larger population (60):** base classes 15 / 6 / 38 / 1 (same order as above). Meaningful headroom
  (≥3% or ≥300 ms-eq) over base on 25/60. Generous one-step beats the 8 ms selected policy by 147.3 ms-eq
  on average (28 wins); two-step by 168.4 ms-eq. The offline larger policies were bounded, not completed:
  4 one-step decision caps and 49 incomplete two-step decisions.
- **Model error (48 matched instances):** search gain (base→strong, correct model) mean 73.1 ms-eq,
  median 0, 18/48 positive. Strong-policy regret: joint 100.1, reverse 60.6, half 50.4, double 29.5,
  long 28.1, short 23.4, independent 8.0, flat 7.0, moderate 5.1, mild 3.2. Regret exceeds the instance's
  search gain on 2–29% of instances depending on the condition. Completion was 100% under every condition
  (support preserved).
- **Admission (common dataset, primary 2387 states / 8578 proposals; larger 2929 / 24752):**
  hard/ready/γ≤0.75 admit 1536–1602 unaffordable primary proposals; expected = γ=1 admits 690;
  γ=1.5 admits 38 and rejects 5114 affordable; γ=2 and the development-selected γ=3 admit 0 but reject
  91–98% of affordable proposals; summed admits 0 and rejects 1348 (19%).
- **Decision (interpretation rules fixed in the protocol):**
  - A1 not met overall (180/240 = 75% < 80%; 10-op stratum 33% < 60%), but met on ≤6 operations (132/144 = 92%).
  - A2 met on the larger population (25/60 = 42% ≥ 25%).
  - Reported outcome: **mixed by size**. Certified low headroom on small graphs; meaningful,
    deadline-limited headroom at scale; analytic bounds at scale are too loose to certify optimality.

## A-7 — Runtime repeatability and recalibrated fidelity

- **Execution:** 18 configurations × 5 balanced blocks × {selected, protected, lookahead} × 2, plus one discarded
  warm-up per configuration. 558 executions. Host load average about 22–27 from other users (recorded), no
  concurrent jobs from this project. Same-policy pairs: 270.
- **Noise floor:** median |difference| 1.38 ms, p90 16.2 ms, p95 (τ) 21.0 ms, max 42.2 ms. Mean signed
  later−earlier +0.50 ms. Block drift −2.6 ms. Configuration τ_c ranges from 0.7 to 36.9 ms.
- **Fidelity:** the model predicts an exact tie in all 162 archived and 180 new selected-vs-comparator pairs, so
  no comparative timing prediction is resolvable. Archived selected-vs-protected agreement is
  5.6% at 2 ms (reproduces the archived figure), 57.4% at τ and 27.8% at τ_c. Pooled over three baselines:
  21.6% / 63.0% / 36.4%. New runs: 9.4% at 2 ms, 70.0% at τ; charges agree on 180/180.
- **Systematic bias:** at runtime the selected rollout is slower than protected (archived 15.6 ms; new 17.3 ms).
  This planning and dispatch overhead is absent from the model.
- **Decision:** H-A6 supported. The archived low agreement is mostly the 2 ms tie threshold relative to timing
  noise, plus a real unmodelled overhead bias. No resolvable comparative timing claim can be made.

## A-8 — Infrastructure incident (not a scientific attempt)

- At 16:42 the shared `/home` filesystem reached 100% (0 bytes free) because of usage outside this project; this
  project's run directories total about 50 MB. The runtime analysis write failed and left one partial
  temp file, which was removed; no source or raw record was truncated (all modules parse; all checkpoints
  verify). On the user's instruction nothing was deleted. All further work ran in a mirror on the root
  filesystem (session scratchpad) with `PYTHONPATH` pinned to the mirror, to be synced back
  once space is available.

## A-9 — Post-execution lint and verification (behaviour-neutral)

- Ruff on all new files: safe auto-fixes (import order, unused imports, `lru_cache`, `range` start), removal
  of three unused locals and one dead `and False` branch, and explicit binding of the checkpoint lambda
  value (the `B023` warnings were false positives because the lambda runs in the same iteration).
  16 cosmetic or deliberate findings remain (blind `except` that records failures; optional `git`
  without `check`).
- **Neutrality checks after the edits:**
  - the regenerated Track D held-out population hash equals the preregistered `instances_sha256`;
  - the full suite passes, 1090 tests and 451 subtests, in a complete mirror;
  - the delivered checkpoints verify;
  - the independent audit reports 0 discrepancies.
- Completed run identities embed the pre-lint source fingerprints. Resuming those run directories with the
  edited source is therefore refused by design; a rerun needs a new run directory.
