# Track A analysis protocol: certified and achievable headroom

The machine-readable version is [`headroom_analysis_protocol.json`](headroom_analysis_protocol.json).
At freeze it is copied into the run directory with its SHA-256 (`analysis_protocol.sha256`), and
every checkpoint identity includes that hash and the analysis-source fingerprints.

## Status of the data

The 240 primary, 60 larger and 48 robustness instances were generated and inspected by the previous
publication study. This analysis is prospective only relative to the new measurements: lower bounds,
stronger offline policies, the common proposal dataset, matched model error and runtime repeatability.
It is not untouched confirmatory evidence. Limits were chosen from pilots on the 60 development
instances and on freshly generated stress-generator instances (seed 424242), never on the evaluated
populations.

## Objective and policy class

`J = E[evidence-ready ms] + cost_weight · E[global charged units]`, using the manifest `cost_weight` (250).
This is a weighted objective, not physical latency. All values are in the adopted-dependency,
supported-guard, world-invariant event-epoch nonanticipative class used by the publication study
(`MatchedReference(invariant, supported_guards, adopted)`).

## Definitions

| Quantity | Definition |
|---|---|
| `L` | Maximum of the valid lower bounds that are available: analytic; clairvoyant (exact per world, else analytic for that world); root-shared relaxation (only when complete); private exact optimum; adopted exact optimum. |
| `U` | Minimum over verified feasible adopted-class policies: the archived online arms, the archived fixed-list reference, generous one-step rollout, two-step rollout, and the adopted exact optimum. |
| Achievable headroom | `J(π_c) − U` |
| Certified upper headroom | `J(π_c) − L`, so `J − U ≤ H* ≤ J − L` |
| Deliberation ceiling | `D(π) + J(π) − L`, where `D(π) = J_serial(π) − J(π)`. Valid only in the matched abstract model, never for asynchronous runtime. |

The bounds are valid for these reasons:
- **Analytic:** no world can finish before its required critical path, pool workload or worker workload is done, or with fewer charges than the union of paid and required identities.
- **Clairvoyant:** it grants information and uses the broader private class.
- **Root-shared:** every nonanticipative policy commits one root batch for all worlds. After that batch, each world's continuation is at least the clairvoyant optimum, and the bound minimises over a superset of root batches.
- **Private exact:** the adopted class is a restriction with the same worlds and objective.

An interrupted minimisation never contributes a lower bound.

## Classification (in this order, mutually exclusive)

1. **EXACTLY CERTIFIED**: `J − L ≤ 1e-6` ms-equivalent.
2. **NEAR-OPTIMAL CERTIFICATE**: `J − L ≤ 2% of J` and `≤ 100` ms-equivalent.
3. **IMPROVEMENT DEMONSTRATED**: `J − U > 1e-6`. It is also flagged *meaningful* at ≥ 2% or ≥ 100 ms-eq on the primary population, and ≥ 3% or ≥ 300 ms-eq on the larger one.
4. **REFERENCE LIMIT REACHED**: no improvement found, and `L` uses an analytic per-world fallback or the adopted exact search hit its limit.
5. **REFERENCE TOO LOOSE**: no improvement found, all relaxations complete, and the certified gap is above the threshold.

"NO IMPROVEMENT FOUND" is reported as the union of 4 and 5 and is never described as optimality.

## Limits

| Component | Limit |
|---|---|
| Clairvoyant per-world exact solve | 3,000,000 states / 120 s |
| Root-shared world solves | 400,000 states / 20 s; 300 s per instance |
| Extended adopted/private exact search (primary only, when archived search had not solved) | 3,000,000 states / 180 s |
| Generous one-step rollout | 30 s per decision on primary, 10 s on larger |
| Two-step rollout | Primary always; larger per the pilot below |
| Policy evaluation | 200,000 states; 900 s (primary) / 1,800 s (larger) |

## Experiments

1. **Historical recomputation** from raw records, implemented independently of the report code.
2. **Lower bounds** for all 240 primary and 60 larger instances. Every bound is validated against every solved exact optimum. Any violation blocks use of that bound.
3. **Stronger offline policies** on 240 + 60 instances, with value ladder, structural analysis and hindsight selectors.
4. **Matched model error** on the 48 robustness instances. Cheap base, strong complete one-step rollout and historical lookahead are each evaluated on the true model under 11 planning-model conditions. This gives `G_search`, `R_model`, how often `R_model > G_search`, and each policy's sensitivity.
5. **Admission** on a common proposal dataset (development, primary, larger) plus trajectory runs with ranking held constant. γ is chosen by the prespecified development rule: the smallest γ with zero unsafe admissions, otherwise minimise unsafe admissions then maximise safe admissions. The complete frontier is always reported.
6. **Runtime repeatability and fidelity**: 18 production configurations × 5 balanced blocks × {selected, protected, lookahead} × 2. Tie tolerances come from same-policy pairs only, before any cross-policy agreement is computed: global τ = 95th percentile, configuration τ_c = 90th percentile. Fidelity is then recomputed at 2 ms, τ and τ_c.

## Statistics

The paired unit is the instance. Clustered sensitivity uses the 20 structural templates of the primary
population (`template = family + 4·((cycle+slack) mod 5)`). Percentile bootstrap uses 4000 draws with
seed 11537, at both instance and template-cluster level. For each result we report the mean, median,
10/25/75/90% quantiles, absolute and relative effects, wins/ties/losses, coverage and solver limits.
Exact expected values carry no Monte Carlo error; runtime timings do. Repetitions of a fixture are not
independent structures.

## Interpretation rules (fixed before measurement)

- **A1 — Certified low headroom**: base is exactly or near-optimally certified on ≥ 80% of the 240 primary instances, and on ≥ 60% within every operation-count stratum.
- **A2 — Meaningful headroom at scale**: `U` meaningfully improves base on ≥ 25% of the 60 larger instances.
- **A3 — Bounds too loose**: neither A1 nor A2 holds, and more than 20% of instances are REFERENCE TOO LOOSE or REFERENCE LIMIT REACHED.
- **A4 — Validity failure**: any bound exceeds a solved optimum, or any `U` policy is infeasible.

Mixed outcomes are reported per stratum.

## Negative controls

- **Single legal action:** constructed witness.
- **Negative stratum:** no speculation; ordinary scheduling headroom is permitted.
- **Loose budgets:** admission rules must agree when every proposal fits.
- **Single deterministic world:** clairvoyant equals exact (unit test).
- **Identical-policy timing:** same-policy repetitions.

## Exclusions

None. Failures, solver limits and deadline fallbacks are preserved and reported.
