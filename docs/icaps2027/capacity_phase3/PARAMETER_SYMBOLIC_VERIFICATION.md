# Parameter-symbolic verification of the Phase 3 rules (V11–V20; population J)

**Status: BOUNDED_VERIFICATION (assumption A8).** Every result below is a statement about one fixed structure over a
bounded parameter box. It is evidence for the theorems; it does not prove them.

Source: `capacity_phase3_symbolic.py`; stage `symbolic` of run `additional-phase3-20261205-r2`
(`symbolic/results.json`). The stage ran under PD-1 with no budget-limited task (PHASE3_DEFECTS_AND_DEVIATIONS.md).

## 1. What is verified

**Structure.** A structure fixes:

- the DAG and the worlds;
- the required sets and outcome labels;
- demands, capacities, costs, budgets and releases.

**Symbolic parameters.** Every residual duration, every world-specific observation duration and every deadline is a
symbolic real in a box:

- durations in `[1/2, 6]`;
- deadlines in `[0, 40]`.

**Encoding.** The *original* policy semantics is encoded directly in QF_LRA:

- precedence and guards;
- budgets and cumulative capacities;
- releases;
- nonanticipativity before the earliest physical distinction.

The Phase 3 rules are then re-encoded symbolically, independently of the engine code.

**Solver.** libz3 through the SMT-LIB2 C API, QF_LRA, single thread, 30 s timeout per query. No query reached the
timeout. The slowest structure query took 0.05 s.

**Population.** The 24 analytical witnesses with timed dispatch, ≤ 3 worlds and ≤ 5 operations. Of the 25 witness
structures, only W22 (local-event dispatch) fails this filter. The structures have 4–12 Boolean and 23–56 real variables.

Each property asks whether a **counterexample exists**: an original policy meeting the deadlines that violates the
derived fact.

- **UNSAT** means no counterexample exists anywhere in the box, for that structure.
- **VACUOUS** means the rule has no instance in that structure, so there is nothing to check.

| property | rule checked | theorem |
|---|---|---|
| V11 | every derived disjunctive order `i ≺ j` holds in every policy meeting D | T3.1 |
| V12 | conditioned observation earliest starts are necessary | T3.2 (first step) |
| V13 | the actual first distinction is never earlier than the conditioned separation `d1` | T3.2 |
| V14 | every forced acquisition is executed in every policy meeting D | T3.4 |
| V15 | a forced identity starts no later than the transferred latest start | T3.4, T3.5 |
| V16 | two justified propagation rounds (E2, d2) remain sound | T3.5, T3.6 |
| V17 | every policy meeting D pays at least the mandatory plus forced charge, so a forced charge above a budget is a valid joint conflict | T3.7 |
| V18 | no original policy has expected objective strictly below the Phase 3 bound X11 of the witness. Concrete durations; independent exact-real physical SMT model | T3.8, T3.9 |
| V19 | the baseline-subtracted scenario-group packing never exceeds the objective. Pure arithmetic | T3.9 |
| V20 | an acquisition forced at larger deadlines is forced at smaller deadlines (monotonicity, so the certified interval is `[0, hi)`) | T3.7 |

## 2. Results on the 24 structures

| property | UNSAT | VACUOUS | SAT (counterexample) |
|---|---|---|---|
| V11 | 16 | 8 | **0** |
| V12 | 24 | 0 | **0** |
| V13 | 24 | 0 | **0** |
| V14 | 21 | 3 | **0** |
| V15 | 21 | 3 | **0** |
| V16 | 24 | 0 | **0** |
| V17 | 24 | 0 | **0** |
| V18 | 24 | 0 | **0** |
| V20 | 21 | 3 | **0** |
| **total** | **199** | **17** | **0** |

**Vacuous cases.**

- V11 is vacuous on W03, W09, W10, W11, W12, W13, W15 and W21. These structures have no incompatible pair with a
  derivable order.
- V14, V15 and V20 are vacuous on W02, W07 and W08. These structures force no acquisition, which is the point of
  W02 (N3.1).

## 3. Controls (SAT expected)

A control checks that the encoding *can* find counterexamples, so that UNSAT is not an artefact of an
over-constrained model.

| control | what it changes | SAT | UNSAT | VACUOUS |
|---|---|---|---|---|
| CONTROL_POLICY_EXISTS | only the policy constraints; a policy must exist | 24 | 0 | 0 |
| CONTROL_V13_OMITTED_CHANNEL | drops one information channel from `d1`; the over-strong claim must be refuted | 2 (W07, W08) | 0 | — (only structures with ≥ 2 distinguishing channels) |
| CONTROL_EQUALITY_PRE_OBSERVATION | weakens the forcing premise `q < d` to `q ≤ d` (a launch exactly at the distinction date) | 20 | **1 (W23b)** | 3 |

**What the controls show.**

- **Policy existence.** Every structure is satisfiable, so no UNSAT above comes from an empty model.
- **Omitted channel.** Dropping a channel makes V13 false on both eligible structures, so the separation rule is
  not stronger than necessary.
- **Equality boundary.** On 20 of the 21 non-vacuous structures the weakened premise admits a counterexample. This
  confirms the strict inequality in T3.4.
  - **W23b.** The weakened control is UNSAT: within the box, every launch exactly at the distinction date is also
    forced in this structure. The control therefore has no discriminating power on W23b.
  - **What this does not mean.** It does not contradict T3.4, which only claims the strict case. It also does not
    weaken V14/V15, which are UNSAT there as everywhere.
  - **Earlier wording.** "Controls SAT" (without qualification) was too strong. The theorem register now reads
    "controls SAT on 48 of 49 non-vacuous instances".

## 4. Group arithmetic (V19)

**Method.** The scenario-group packing is checked as pure arithmetic. The vertices of the weight polytope
`{α ≥ 0, Σ_{C∋w} α_C ≤ 1}` are enumerated exactly (Gauss–Jordan over the rationals), with one QF_LRA query per
vertex.

**Scope.** The check covers `m = 3` and `m = 4`, the only sizes for which X10 is used. For `m = 2` the proper
groups are singletons, so packing is trivial.

| structure | property | vertices | answer | seconds |
|---|---|---|---|---|
| group-packing-3 | V19 | 15 | UNSAT | 0.19 |
| group-packing-3 | CONTROL_V19_OVERWEIGHT | 64 | SAT (weight 2 on one group) | 0.63 |
| group-packing-4 | V19 | 51 | UNSAT | 0.75 |
| group-packing-4 | CONTROL_V19_OVERWEIGHT | 1024 | SAT (weight 2 on one group) | 14.58 |

**Encoding history.** The first encoding was one nonlinear z3 query, and it hung (DEVELOPMENT_LOG entry 5).

## 5. Scope and limits

- **Fixed structures (A8).** UNSAT is a statement about that structure and that box. Larger structures,
  durations outside `[1/2, 6]` and more than three worlds are not covered.
- **Encoding errors.** The symbolic rules are re-encodings, so an error made identically in the theorem, the engine
  and the encoding would not be caught. The controls and the independent physical model in V18 reduce, but do not
  remove, that risk.
- **V18 uses concrete durations.** It checks X11 on each witness (for example 19/3 on W01, 53/12 on W19), not over
  the box. All 24 queries are UNSAT, each in under 0.02 s.
- **No human review.** This verification does not replace the human proof review (Phase 4 P0-2).

## 6. Reproduce

```bash
.venv/bin/python scripts/parsec.py research capacity phase3 stage symbolic --out <new directory>
```
