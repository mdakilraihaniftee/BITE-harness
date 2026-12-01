# Track A: certified and achievable headroom of protected fixed-obligation scheduling

Run: `outputs/parsec_vl/icaps2027-headroom/run-20261130/` (protocol SHA-256 `354c86eb…6912`, frozen before
any new held-out or larger measurement). Protocol: [`HEADROOM_ANALYSIS_PROTOCOL.md`](icaps2027/headroom_recovery/HEADROOM_ANALYSIS_PROTOCOL.md).
Log: [`DEVELOPMENT_LOG.md`](icaps2027/headroom_recovery/DEVELOPMENT_LOG.md) A-0 to A-8.
All objectives are **weighted ms-equivalent** (evidence-ready ms + 250 per charged unit), not physical latency,
unless labelled runtime.

## 1. Executive outcome

**Track A is completed. The finding depends on graph size and does not fit a single outcome label.**

| Question | Answer |
|---|---|
| Is the protected base near-optimal on small graphs? | Yes, certified. Exactly or near-optimally certified on 132/144 primary instances with ≤ 6 operations (92%). |
| Over the whole primary population? | 180/240 (75%). This is below the preregistered 80% A1 threshold; the 10-operation stratum is certified on only 16/48. |
| Does meaningful headroom exist at scale? | Yes. On the 60 larger instances (12–30 operations), stronger offline policies beat the base by ≥ 3% or ≥ 300 ms-eq on 25/60 (A2 met). |
| Does the planning deadline hide improvements? | Not on the primary population: generous one-step rollout equals the 45 ms anytime policy on 240/240. **Yes on larger graphs:** generous one-step beats the 8 ms selected policy by 147 ms-eq on average (28/60 wins). |
| Are the bounds informative at scale? | No. Only analytic bounds are available at 12–30 operations; certified gaps are loose (mean 362 ms-eq for the base). |
| Does model error rival search gain? | Only for severe errors. Joint, reverse and half-duration errors cause 50–100 ms-eq of strong-policy regret against a matched 73 ms-eq search gain. Mild and moderate errors cost 3–5 ms-eq. |
| Is admission safety separable from optimisation? | Yes. On one common proposal dataset, every γ ≤ 1, expected-cost, ready-only and hard-cap rule admits unaffordable proposals. Every rule that admits none rejects 19–98% of affordable ones, except the exact rule (the ground truth). |
| Is the 5.6% timing agreement meaningful? | No. The model predicts exact ties for every comparator pair. Same-policy noise (p95 21 ms) explains most of the disagreement, and a systematic runtime overhead of the selected rollout (~16 ms) explains the rest. |

Interpretation under the preregistered rules: **A1 not met overall** (met on ≤ 6 operations), **A2 met**,
**A3 applies at scale** (bounds too loose to certify), **A4 did not occur** (0 validity failures).

## 2. Historical research background

PARSEC-VL schedules already-authorised conditional tool investigations. Dispatches are irreversible charges
against global and per-actor budgets, and fixed mandatory sets are revealed by observation probes. Earlier
work established scenario-wise affordability protection (208/240 vs 240/240 robust completion for hard cap
vs protected) and structured shielded rollout. The specialised rollout bound was later found algebraically
equal to a generic future-cost bound. This report quantifies how much scheduling improvement remains once
affordability is protected.

## 3. Independent review findings, reproduced (RECOMPUTED FROM RAW RECORDS)

All recomputed by `scripts/icaps_headroom_analysis.py` and independently by `scripts/audit_icaps_headroom.py`;
every value matches the archive.

| Finding | Value |
|---|---:|
| Operational improvement of selected over base | 71.45 ms-eq (74 wins / 166 ties / 0 losses) |
| Serialized improvement | mean 64.03, median −1.96; 67 wins / 173 losses |
| Ties → losses, wins → losses | 166, 7 (96% of losses originate from ties) |
| Serialized decision cost: base / selected / extra | 0.306 / 7.728 / 7.421 ms |
| Hindsight base-or-selected selector | 66.98 (+2.95 ms-eq, 0.063%) |
| Concentration of improvement, top 10 / 20 / 30% | 68.43% / 93.07% / 99.98% |
| Exact-solved cheap-policy optimality (archived 133) | base 117, lookahead 103, fixed 101, selected 131 |
| Adopted vs clairvoyant, 126 jointly solved | 217.61 ms-eq, 5.81% |
| Base optimality certificates (adopted optimum or matching clairvoyant) | **118** (claim verified) |

The archived verifier (`run_icaps_publication.sh --verify`) passes all 12 tiers, the preregistration hash
and the 18 claims (VERIFIED FROM ARCHIVED ARTIFACTS).

## 4. Corrected headroom definitions

`H_achievable = J(π) − U ≤ H* = J(π) − V* ≤ H_certified = J(π) − L`.
- **L** is the maximum of: the analytic bound; per-world clairvoyant optima (analytic fallback per world); the
  root-shared partial-information relaxation (only if complete); and the private or adopted exact optima.
- **U** is the minimum over verified feasible adopted-class policies.

Each instance is classified as EXACTLY CERTIFIED, NEAR-OPTIMAL (≤ 2% and ≤ 100 ms-eq), IMPROVEMENT DEMONSTRATED,
REFERENCE LIMIT REACHED or REFERENCE TOO LOOSE. NO IMPROVEMENT FOUND is the union of the last two and is never
read as optimality.

The deliberation ceiling `D(π) + J(π) − L` holds only in the matched abstract model.

## 5. Existing-data recomputation

See §3. All archived quantities reproduce exactly, and the archived 5.6% agreement is reconciled in §12.

## 6. Exact-reference and lower-bound validity

- **Analytic bound** (critical path, pool workload, worker workload, union charge): implemented independently
  of the rollout bounds, with a hand-computed witness.
- **Clairvoyant bound:** per-world exact solve of the broader private class; an interrupted solve
  contributes only its world's analytic bound.
- **Root-shared relaxation:** shares only the root batch across worlds and minimises over a superset of
  root batches.
- **Extended exact search:** 3M states / 180 s.
- **Validation:** 37 unit tests check the ordering analytic ≤ clairvoyant ≤ root-shared ≤ exact; agreement with
  the independent exhaustive enumerator; that the clairvoyant bound equals the exact optimum in a single
  deterministic world; and the limit fallback. **Zero violations** of L ≤ V* on all 220 primary instances
  with an exact optimum, and zero cases with U < V*.
- **Coverage:** adopted exact 220/240 (archive 133). L sources on the primary population: private exact 106,
  analytic 58, adopted exact 39, clairvoyant 23, root-shared 14. On the larger population: analytic 60/60
  (every clairvoyant world hit 400k / 20 s; the pilot showed 3M / 120 s also fails at 14–30 operations).

## 7. Cheap-policy headroom

| Primary (240) | Exactly certified | Near-optimal | Improvement demonstrated | Limit reached | Too loose |
|---|---:|---:|---:|---:|---:|
| Protected base | 157 | 23 | 57 | 3 | 0 |
| Selected rollout | 200 | 23 | 10 | 7 | 0 |

| Base by operations | 4 | 5 | 6 | 8 | 10 |
|---|---:|---:|---:|---:|---:|
| Certified (exact + near) / 48 | 47 | 47 | 38 | 32 | 16 |

- **Base:** achievable headroom 82.7 ms-eq mean (1.31%; median 0; 95% CI 59.1–111.0; template-cluster
  CI 37.0–135.9). Certified upper 96.55 ms-eq (1.56%). Meaningful on 56/240.
- **On the 220 exact-solved instances:** base optimal on 157 (mean gap 1.31%); lookahead 121 (2.66%); fixed-list
  115 (2.54%); selected 200 (0.21%).

## 8. Stronger offline policy findings

| | Primary mean J | Larger mean J |
|---|---:|---:|
| Protected critical-path, no speculation ("wait") | 5173.0 | 13153.6 |
| Protected base | 4779.6 | 13123.3 |
| Historical lookahead | 4863.7 | 12972.1 |
| Protected fixed priority | 4849.1 | 12969.7 |
| Generic bounded rollout | 4708.4 | 13021.2 |
| Selected anytime rollout | 4708.1 | 12960.9 |
| Generous one-step rollout | 4708.1 | 12813.7 |
| Two-step rollout | 4697.2 | 12792.6 |
| Best-known feasible U | 4696.8 | 12791.6 |
| Lower bound L | 4683.0 | 12760.9 |

On the primary population, two-step rollout improves the selected policy on 26/240 instances (mean
10.9 ms-eq; CI 4.8–18.9), almost all at 8–10 operations. On the larger population, relaxing the deadline is
worth 147 ms-eq on average, and two-step 168 ms-eq. Those runs hit 4 one-step caps and 49 incomplete
two-step decisions, so the larger offline values are bounded feasible policies, not completed rollouts.

The serial mandatory arm was not recorded in the archive and was not added, so the ladder starts at
parallel no-speculation. Effects are not additive; each row is a separate policy.

## 9. Gain concentration and structural explanation

- **Concentration:** the top 10% of instances account for 68% of the selected policy's improvement. They are
  dominated by 10-operation graphs (18/24) and the shared-prefix (9) and low-reuse (7) families.
- **Primary correlates of base achievable headroom (Spearman):** operation count +0.56, root ready width
  +0.57, mandatory-set overlap (Jaccard) −0.49. Budget tightness, world count, actor count and observation
  timing are weak (|ρ| ≤ 0.12).
- **Larger population:** operation count +0.31, worlds +0.23, actors −0.47.
- **By family (larger, mean achievable over base):** low-reuse 548, three-observation 350, shared-prefix 322,
  negative/no-speculation 106 ms-eq.

Headroom therefore grows with graph size and ready width and shrinks when worlds share mandatory work.

## 10. Model error versus search value (matched, 48 instances)

Search gain (base → strong, correct model): mean 73.1 ms-eq, median 0, positive on 18/48.

| Planning-model condition | Strong regret, mean ms-eq | Fraction where regret > search gain | Cheap-base sensitivity |
|---|---:|---:|---:|
| joint (reversed prior, 0.65× durations) | 100.1 | 29% | 70.0 |
| reverse prior | 60.6 | 25% | 67.5 |
| half durations | 50.4 | 25% | 25.1 |
| double durations | 29.5 | 19% | −18.6 |
| long (1.65×) | 28.1 | 15% | −23.4 |
| short (0.65×) | 23.4 | 19% | 12.7 |
| independent (wrong correlation) | 8.0 | 13% | 14.6 |
| flat prior | 7.0 | 17% | 27.8 |
| moderate | 5.1 | 6% | 9.0 |
| mild | 3.2 | 2% | 0.0 |

Completion is 100% under every condition, because the true support is preserved. H-A4 is supported only for
severe errors: in those regimes, better probability and duration models would be worth about as much as
additional search. Support omission is a different failure, covered by the production fail-closed control.

## 11. Admission safety and permissiveness (common proposal dataset)

Primary population: 2387 observable states, 8578 proposals; every rule classifies the same proposals.
The ground truth is exact scenario-wise affordability, so the exact rule's zero error is tautological.

| Rule | Affordable admitted | Unaffordable admitted | Affordable rejected | Instances with unsafe admission | Trajectory robust completion |
|---|---:|---:|---:|---:|---:|
| Hard cap / INTENT-style γ=0.5 | 6976 | 1602 | 0 | 59 | 208/240 |
| Ready-only | 6976 | 1536 | 0 | 59 | 208/240 |
| Expected cost = γ=1 | 6976 | 690 | 0 | 47 | 215/240 |
| γ=1.5 | 1862 | 38 | 5114 | 7 | 236/240 |
| γ=2 | 625 | 0 | 6351 | 0 | 240/240 |
| γ=3 (development-selected) | 144 | 0 | 6832 | 0 | 240/240 |
| Summed obligations | 5628 | 0 | 1348 | 0 | 240/240 |
| Exact scenario-wise | 6976 | 0 | 0 | 0 | 240/240 |

Larger population (24,752 proposals): unsafe proposals exist on 16–19 instances, but every rule completes all
60 trajectories under the fixed ranking. Unsafe admissibility does not always become failure.

The INTENT adaptation replaces a learned single-trajectory forecast with the declared finite support. It does
not reproduce INTENT, and INTENT's own hard-cap behaviour is not claimed to fail. Information closure is
enforced by the abstract model and by the production executor; the raw ledger is affordability-only (9 tests).

## 12. Runtime repeatability and fidelity (FIXTURE; local synthetic transports)

- **Same-policy noise (270 pairs):** median |Δ| 1.38 ms, p90 16.2, p95 τ = 21.0, max 42.2. Configuration τ_c
  ranges 0.7–36.9 ms. Warm-up drift −2.6 ms. Order effect +0.5 ms.
- **Model ties:** the model predicts an exact tie for **every** comparator pair (162 archived, 180 new). No
  comparative prediction is resolvable.
- **Archived selected-vs-protected agreement:** 5.6% at 2 ms (reproduces the archive), 57.4% at τ, 27.8% at τ_c.
  Pooled over the three model-replayed baselines: 21.6% / 63.0% / 36.4%.
- **New runs:** 9.4% at 2 ms, 70.0% at τ. Charges agree 180/180.
- **Systematic bias:** the selected rollout is slower at runtime than the protected base (archived 15.6 ms, new
  17.3 ms). The model does not represent this.

H-A6 is supported, and model timing remains unable to predict small comparative differences.

## 13. Negative findings

- A1 (certified low headroom) is not met overall.
- At scale, bounds are analytic and too loose to certify.
- The deployed 8 ms planning cap leaves 147 ms-eq of achievable improvement on larger graphs.
- No resolvable model timing prediction exists.
- The development-selected γ = 3 rejects 98% of affordable proposals.
- On larger graphs, a hindsight choice among cheap policies (211.5 ms-eq over base) beats always using the
  selected rollout once deliberation is counted (115.7).

## 14. Scientific interpretation

- **Small graphs:** once affordability is protected, the cheap protected base is certified optimal or within
  2% on almost all instances with ≤ 6 operations, so extra planning cannot pay off there.
- **Larger graphs:** opportunity grows with size and ready width. A strong but slower one-step or two-step
  rollout finds it; the current deadline does not. This motivates selective deliberation on wide graphs.
  Direction B could be reconsidered here, but only because computation, not search quality, limits attainment.
- **Model error:** severe planning-model errors cost about as much as the available search gain.
- **Admission:** exact scenario-wise admission is the only rule evaluated that is both safe and fully permissive.
  This supports "admission before optimisation".

## 15. ICAPS short-paper recommendation

A short empirical paper (4 pages) is supportable. Suggested title: *Admission Before Optimization:
Feasibility, Headroom, and Deliberation in Budget-Constrained Speculative Scheduling*. Its claims:
1. a common-dataset admission comparison;
2. certified low headroom on small conditional graphs, with exact references for 220/240;
3. size-dependent, deadline-limited headroom on larger graphs;
4. model error comparable to search gain under severe misspecification;
5. honest timing-fidelity limits.

The primary population was previously inspected, so it is not confirmatory. The larger-graph headroom is
demonstrated, not certified. A long methodology paper is not supported by Track A.

## 16. Reproduction commands

See [`HEADROOM_REPRODUCIBILITY.md`](icaps2027/headroom_recovery/HEADROOM_REPRODUCIBILITY.md). In short:
- `bash scripts/run_icaps_headroom.sh --full RUN` (frozen tiers and analysis);
- `python scripts/icaps_runtime_repeatability.py run|analyze RUN`;
- `python scripts/icaps_headroom_figures.py RUN RUN_D`;
- `python scripts/audit_icaps_headroom.py RUN RUN_D`;
- `python scripts/icaps_headroom_claims.py RUN RUN_D`;
- `python scripts/accept_icaps_headroom.py RUN RUN_D`.

## 17. Verification

- **Tests:** full regression 1090 passed, 451 subtests (3 pre-existing pandas warnings). New tests: 37 headroom,
  9 information closure, 122 recovery.
- **Checkpoints:** every Track A tier verifies.
- **Independent audit:** 42 checks, 0 discrepancies.
- **Claim manifest:** 7 Track A claims with evidence hashes.
- **Acceptance ledger:** [`REQUIREMENTS_ACCEPTANCE.md`](icaps2027/headroom_recovery/REQUIREMENTS_ACCEPTANCE.md).
- **Isolated reproduction and delivery checksums:** see the delivery section of the reproducibility guide.
- **Real-tool execution:** NOT EXECUTED — EXTERNAL AUTHORIZATION REQUIRED.
