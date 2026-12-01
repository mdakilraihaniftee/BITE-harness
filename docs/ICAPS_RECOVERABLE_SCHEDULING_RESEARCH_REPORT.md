# Track D: recoverable speculative admission with alternative fulfillment

Run directories: `outputs/parsec_vl/icaps2027-recovery/run-20261130/` (analytical, development, stress, held-out)
and `run-20261130-dev2/` (development with the hybrid arm). Development log entries D-0 to D-7 are in
[`docs/icaps2027/headroom_recovery/DEVELOPMENT_LOG.md`](icaps2027/headroom_recovery/DEVELOPMENT_LOG.md).
Theory notes: [`RECOVERY_THEORY.md`](icaps2027/headroom_recovery/RECOVERY_THEORY.md).
Literature: [`LITERATURE_METHOD_CARDS.md`](icaps2027/headroom_recovery/LITERATURE_METHOD_CARDS.md).

## A. Executive outcome

| Stage | Status | What it establishes |
|---|---|---|
| D1, alternative fulfillment after protected revelation | **COMPLETED** | Exact reference, independent enumerator, sufficiency theorem, verified per-world construction (171 certificates over the development, stress and held-out tiers, i.e. 228 instances; 0 unsound), generic comparators, opportunity analysis |
| D2, progressive nonanticipative recovery | **COMPLETED as an empirical study; no differentiated method** | Exact AND-OR reference, mandatory and additional counterexamples, independent certificate verifier, reuse and repair, strong incremental comparison, frozen held-out confirmation |
| D3, multiple concurrent declarations | **DEFERRED** | Prerequisite (a differentiated D2 method) not established; no shared-budget implementation |
| Production integration of a Track D contract | **NOT COMPLETED** | No differentiated method to integrate; the fixed-obligation production contract is unchanged |

**Supported claim (empirical):** with alternative routes and progressive observations, the admission rules
used in practice are unsafe or overly conservative. On 120 held-out instances (2202 identical queries):
- the hard cap admitted 752 nonviable proposals;
- fixed cheapest-route reservation admitted 84;
- the per-world clairvoyant relaxation admitted 1;
- conservative union reservation rejected 92% of viable proposals.

An exact nonanticipative viability shield built on a generic memoised AND-OR solver made no errors and
cost 0.12 ms per query at 5–12 operations. Under that shield, cheap protected route heuristics leave
large regret (36.8% mean), and generic two-step rollout recovers almost all of it (0.36%).

**Not supported:** a differentiated certificate reuse or repair algorithm. Under exact labels the hybrid
reuse-first method was 5% faster than the generic incremental solver (preregistered threshold: 25%), and
bounded branch repair was slower. Reuse without repair is 30× faster at 13–22 operations but rejects
15–28% of viable proposals. That is a speed-for-permissiveness trade, not a dominating method.

## B. Research gap

The fixed-obligation contract (Track A) fixes one mandatory set per world. Real investigations may satisfy
a requirement by several tool routes. Speculative spending must then preserve a *single observation-respecting*
recovery policy. Per-world affordability no longer suffices (Proposition 2), and selecting routes in the
cheapest affordable way becomes NP-hard with several budget coordinates or shared operations.

## C. Prior work (see method cards)

| Topic | Closest work | Relation |
|---|---|---|
| Certificate = robust policy | Strong planning under partial observability (Bertoli et al. 2001) | A verified certificate is a strong contingent plan; no originality claimed |
| Viability-preserving admission | Supervisory control and viability kernels; Banker-style safe states | Standard "stay in the safe set" filter |
| Recoverable robustness | Liebchen et al. 2009; Büsing et al. 2011 | Two-stage recovery with discrete scenarios; our problem adds multistage information and irreversible per-step spend |
| Decision-dependent information | Vayanos et al. (robust optimisation with decision-dependent information discovery) | Same nonanticipativity structure in a MILP formulation |
| Multi-mode / alternative activities | Kolisch & Drexl (feasibility NP-complete with ≥ 2 nonrenewable resources); Yu, Wang & Chen 2025 | Hardness and flexible structure are known |
| Projected tool-cost admission | INTENT (γ·projected cost ≤ remaining budget) | Learned single-trajectory forecast; no per-world or nonanticipative guarantee |

Unresolved overlap: plan repair in FOND/contingent planning and multistage recoverable robustness were not searched.

## D. Formal problem

Operations have actors, nonnegative charges and OR-prerequisites. Worlds fix outcome labels (`failed` = paid
but unusable) and requirements, where each requirement lists alternative routes. Budgets are global plus one
per actor. A completed operation reveals its label, and the support is the set of consistent worlds.
Exact definitions are in `RECOVERY_THEORY.md`.

## E. Theoretical analysis

- **Lemma 1:** waiting and one-at-a-time dispatch are without loss for viability (no deadlines, declared outcomes).
- **Proposition 2:** per-world affordability is necessary, not sufficient.
- **Theorem 3:** D1 protected revelation is sufficient, not necessary.
- **Proposition 4:** certificate restriction preserves nonanticipativity and legality, but budgets must be re-verified.
- **Theorem 5:** an inductive soundness argument for a certified admission controller under atomic installation.
- **Complexity:** known reductions (PARTITION, weak; Hitting Set). No new hardness is claimed.

## F. Counterexamples

The analytical population has 30 witnesses with hand-derived labels; all agree with the exact solver and
the independent bitmask enumerator. Five are per-world feasible but nonviable: the mandatory §94 witness,
indistinguishable worlds, a common-route premium, an information-dependent route, and a three-world
progressive OR witness. One hand label was initially wrong (`progressive-or`); this was recorded and
corrected after both solvers agreed.

Ten certificate defects are each rejected by the independent verifier for the intended reason: missing
branch, hidden-world decision, unsatisfied terminal, missing dependency, repeated operation, budget
overrun, stale state, reuse of a failed operation, and an unsupported world.

## G. Exact references

- **Memoised AND-OR solver** (`Exact`): three-valued, with an explicit LIMIT.
- **Independent enumerator** (`enumerate_viable`): bottom-up over bitmasks, sharing no code with `Exact`.
- **Single-world minimum-cost solver:** checked against brute-force subset enumeration on development instances.

Coverage:
- the held-out roots all solved (107 FEASIBLE, 13 INFEASIBLE);
- the stress profile had 1 LIMIT at 5 s among 48 instances with 9–22 operations;
- the generator used a greedy upper-bound budget for 2 stress instances where exact minimum-cost search hit its limit (marked `-ub`).

## H. Development process

| Attempt | Result | Decision |
|---|---|---|
| D-1 model and witnesses | Exact = enumerator on 30 witnesses and 36 development instances | retain |
| D-2 feasibility bottleneck | ≤ 2 ms at ≤ 12 operations; infeasibility proofs cost more | generic solving is cheap at tool scales |
| D-3/D-5 reuse, repair, baselines | Reuse sound but 16% viable rejected; repair slower than fresh | reject repair as a computational contribution |
| D-4 opportunity | Greedy 30–43% regret; two-step rollout 0.74% | opportunity exists, generic rollout captures it |
| D-6 hybrid | −3% vs incremental | reject (generic-solver equivalence) |
| Fixed-route baseline correction | Prerequisite closure made smarter before confirmation | stronger comparator |

## I. Selected methodology

Exact nonanticipative viability shield: a generic persistent-memo AND-OR solver whose certificates are
independently verified. Operational decisions use two-step rollout under the shield. This is established
machinery; it is selected because it was the simplest method with exact labels and competitive computation.

```text
admit(P, S, A):
    if A is illegal or c(P ∪ A) > B: PROVEN_INADMISSIBLE
    for each outcome class S_k of A:
        status = AND-OR(P ∪ A, S_k)   # persistent transposition table
        LIMIT -> NOT_CERTIFIED; INFEASIBLE -> PROVEN_INADMISSIBLE
    certificates = extract(...); verify(...) independently
    CERTIFIED_ADMISSIBLE
```

## J. Experimental design

- **Preregistration:** `run-20261130/preregistration.json` (SHA-256 `e3bc2ba7…d8f`), written before the held-out run.
- **Population:** 120 held-out instances (seed 90127), 20 per family: disjoint, shared_prefix, early_commit,
  progressive, multi_coord, loose. Each has 3 seeded identical proposal sequences of up to 12 steps and
  up to 4 proposals per step.
- **Limits:** 200k states / 5 s per admission solve.
- **Unknown labels:** excluded from the confusion matrices and reported separately (none occurred on held-out).

## K. Safety and permissiveness (held-out)

| Method | Viable admitted | Nonviable admitted | Viable rejected | Nonviable rejected | Instances with false-safe |
|---|---:|---:|---:|---:|---:|
| Exact shield (incremental) | 896 | 0 | 0 | 1306 | 0 |
| Hybrid / repair | 896 | 0 | 0 | 1306 | 0 |
| Certificate reuse only | 762 | 0 | 134 | 1306 | 0 |
| Per-world relaxation | 896 | 1 | 0 | 1305 | 1 |
| Fixed cheapest-route reservation | 658 | 84 | 238 | 1222 | 21 |
| Conservative union | 74 | 0 | 822 | 1306 | 0 |
| Hard cap | 896 | 752 | 0 | 554 | 93 |

The per-world relaxation was false-safe only once on the generated families. The tension needs commitments
before revelation, which the generator rarely creates. The analytical witnesses show it deterministically.

## L. Repeated admission computation

| Method | Held-out mean ms (median, p95) | Stress (9–22 ops) mean ms (p95) |
|---|---|---|
| Fresh exact | 0.177 (0.052, 0.73) | 2.14 (8.5) |
| Generic incremental (selected) | 0.116 (0.017, 0.52) | 1.56 (5.8) |
| Hybrid reuse-first | 0.110 (0.038, 0.49) | 1.53 (5.9) |
| Reuse + branch repair | 0.191 (0.050, 0.89) | 2.89 (11.1) |
| Reuse only (not exact) | 0.035 (0.028, 0.09) | 0.047 (0.13) |

All values are far below tool-call durations (hundreds of ms). Computation reduction is not execution acceleration.

## M. Alternative fulfillment: operational opportunity (held-out, single-worker regime)

| Policy | Mean regret vs exact robust optimum | Median | Optimal | ≥ 5% regret | Robust failures |
|---|---:|---:|---:|---:|---:|
| Cheapest-route greedy | 49.1% | 32.8% | 30/107 | 73 | 0 |
| Fastest-route greedy | 39.9% | 18.8% | 31/107 | 71 | 0 |
| Combined greedy | 36.8% | 18.8% | 34/107 | 69 | 0 |
| Fixed routes (best robust policy) | 14.6% | 0% | 45/77 | 27 | 30 |
| One-step rollout | 3.8% | 0% | 80/107 | 24 | 0 |
| Two-step rollout | 0.36% | 0% | 103/107 | 3 | 0 |

The regime has one worker and charges weighted at 250 ms-eq per unit. Parallel speculation is not
modelled in Track D, so these values are not runtime latencies.

## N. Progressive observations

D1 protected revelation certified 90/120 held-out instances (0 unsound). It was NOT_APPLICABLE on 20, where
revelation requires an earlier route commitment or arrives in stages; there the D2 exact shield is required.
Restricting certificates after an observation never failed verification. Restricting them after extra
speculative spend failed on 15–28% of viable proposals, which is the reuse rejection rate.

## O. Shared budgets (D3)

Deferred. No implementation, no results. The Cartesian-sum decomposition is documented only as a
conservative bound for independent supports with disjoint identities.

## P. Scalability and robustness

- **Scaling:** exact root viability grows from milliseconds to seconds near 21–22 operations; one LIMIT among 48 stress instances.
- **Model error:** not evaluated for Track D. Viability does not depend on probabilities. Operational ranking error was studied in Track A only.
- **Unsupported outcomes:** the verifier rejects certificates for unsupported worlds. The production fail-closed path exists only for the fixed-obligation contract.

## Q. Production integration

Not completed. The opt-in fixed-obligation contingent executor is unchanged. A Track D contract would need
alternative rows in the ledger obligations, certificate installation under the ledger lock, and race tests.
None of this was implemented because no differentiated method was selected.

## R. Novelty assessment

Classification: **(5) empirical research opportunity without algorithmic originality**, downgraded from the
pre-development estimate of (3) after H-D3 failed. The certificate is a strong contingent plan; reuse after
observations is immediate; repair is ordinary plan repair; and incremental memoisation is the strongest
computational option. The defensible contribution is the matched empirical characterization of admission
safety and permissiveness, and of route-selection opportunity, under alternative fulfillment.

## S. Negative results

- H-D3 negative: certificate reuse/repair does not beat generic incremental solving under exact labels.
- Branch repair is slower than a fresh solve.
- Reuse-only loses 15–28% of viable proposals.
- The generator rarely produces per-world false-safe cases.
- D3 and production integration were not reached.

## T. Verification and reproduction

- **Tests:** `tests/parsec_vl/test_recovery.py` (122 tests): witnesses, defects, enumerator agreement, min-cost cross-check, soundness of all exact-based methods, false-safe demonstrations.
- **Commands:** in [`HEADROOM_REPRODUCIBILITY.md`](icaps2027/headroom_recovery/HEADROOM_REPRODUCIBILITY.md).
- **Analysis:** `scripts/icaps_recovery_analysis.py`. **Figures and tables:** `scripts/icaps_headroom_figures.py`.

## U. Publication strategy

Track D is not ready as a methodology paper. Its supported findings could form a section or companion
empirical note on admission safety under alternative fulfillment, or a workshop paper. A methodology
contribution would need either a reuse or repair mechanism with a proven locality or complexity property,
or a regime (much larger graphs or much higher query rates) where generic incremental solving fails while
certificates stay exact.

## Mandatory questions

1. **Problem:** preserving robust nonanticipative recoverability during irreversible speculative admission when requirements admit alternative routes.
2. **Why it matters:** fixed-obligation admission does not transfer. Per-world and fixed-route checks admit unrecoverable spend, and the hard cap admits 752 nonviable proposals on held-out.
3. **Track A on fixed-obligation headroom:** the result depends on size. The protected base is certified exactly or near optimal on 92% of primary instances with ≤ 6 operations, and 75% overall (220/240 exact references). Meaningful but deadline-limited headroom appears on 25/60 larger graphs, where only loose analytic bounds exist. See `ICAPS2027_HEADROOM_RESEARCH_REPORT.md`.
4. **Corrected hypothesis:** that independent per-world witnesses certify safety. They do not (Proposition 2, five witnesses).
5. **Why alternative fulfillment:** it creates real route-selection value (36.8% greedy regret) that fixed obligations cannot express.
6. **When per-world witnesses suffice:** under protected revelation (Theorem 3), certified on 90/120 held-out.
7. **When they fail:** when route commitments precede revelation, observations are indistinguishable, or a common route is required.
8. **What the certificate proves:** a verified observation-indexed policy that completes every supported world within all budget coordinates.
9. **How nonanticipativity is preserved:** children are keyed only by revealed labels, and node supports must equal the worlds that reach them; the verifier checks both.
10. **Prior art:** the AND-OR recursion, the safe-set filter, plan reuse and repair, memoisation, and the hardness reductions.
11. **Proposed mechanism:** verified certificate reuse with bounded branch repair, plus a hybrid fast path.
12. **Beats generic incremental?** No (−5% vs the 25% threshold); repair is slower.
13. **Safe?** Yes for all exact-based and certificate methods: 0 false-safe on 2202 held-out queries.
14. **Conservative rejection:** reuse-only 15% (held-out), 28% (stress); exact methods 0%.
15. **Better scheduling decisions?** Generic two-step rollout under the shield does (0.36% regret vs 36.8% greedy). The certificate mechanism does not change decisions.
16. **Survives computation?** Admission costs ≤ 2 ms per query at ≤ 22 operations, negligible next to tool durations. No runtime measurement for Track D.
17. **Beneficial structures:** progressive and shared-prefix families show the largest greedy regret; early-commit and progressive families need D2 (D1 not applicable).
18. **Defeating structures:** larger graphs make exact proofs expensive (seconds at about 22 operations); reuse then loses permissiveness.
19. **Exact coverage:** all held-out roots and queries were labelled; 1/48 stress roots hit the limit.
20. **Strongest defensible claim:** under alternative fulfillment, only exact nonanticipative admission is both safe and permissive among the evaluated rules, at sub-millisecond-to-millisecond cost with standard memoised AND-OR search. Cheap route heuristics leave large operational regret that standard rollout recovers.
