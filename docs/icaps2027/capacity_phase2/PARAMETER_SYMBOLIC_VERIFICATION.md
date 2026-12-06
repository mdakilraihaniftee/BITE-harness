# Parameter-symbolic verification V1–V10 (Gate I)

Implementation: `capacity_symbolic.py`. Solver: libz3 through ctypes, with the
SMT-LIB2 text recorded for every query. Population I has 24 structures, 20 of
them structurally distinct, frozen in `populations/symbolic.json`.

## Encoding (independent of the relaxation)

For a fixed structure the symbolic reals are:
* residual durations (shared across worlds) and world-specific observation
  durations, in the box [1/2, 6];
* deadlines in [0, 40];
* every physical start, with a Boolean presence for every operation in every
  world;
* the interval endpoints `a < b` of an energetic witness.

The structure itself is fixed: DAG, worlds, required sets, outcome labels,
demands, capacities, costs and budgets.

The original semantics are encoded directly:
* precedence;
* required presence;
* guard eligibility;
* irreversible budgets;
* cumulative capacity, by the start-event encoding;
* **nonanticipativity.** Two worlds launch identically before the earliest
  physical observation completion that distinguishes them, whether by an
  outcome difference or by a duration revealed at the shorter completion.

Separation dates are therefore derived from symbolic observation timing. They
are always realizable, because they are never free symbols. The transferred
latest start is never imposed on the policy.

Each property is encoded as the **existence of a counterexample**. UNSAT over
the box is bounded evidence for that structure, not a general theorem.

## Results (r3, `tables/T16_symbolic`)

| Property | Meaning of a SAT answer (counterexample) | Result |
|---|---|---|
| V1 start transfer | a feasible original policy starts a forced residual later than the greatest table | UNSAT on 24/24 |
| V2 forced paid set | a feasible policy omits a forced identity | UNSAT on 24/24 |
| V3 earliest window | the W3 earliest bound excludes a feasible launch | UNSAT on 24/24 |
| V4 compulsory overlap | a start in its window has less occupation than ω | UNSAT (structure-free) |
| V5 energetic necessity | a feasible policy contradicts a claimed overload | UNSAT on 24/24 |
| V6 scalar monotonicity | the excess at `D' ≥ D` exceeds the excess at `D` | UNSAT on 24/24 |
| V7 candidate completeness | S4 finds a root that S2's candidates miss | **not symbolic**: 144/144 sampled rational instances agree |
| V8 expected subset lift | a feasible completion vector contradicts the lift | UNSAT: 3 QF_LRA (fixed masses) and 3 QF_NRA (symbolic masses) |
| V9 conflict-core reduction | a reduced subset conflict is invalid without the removed deadlines | UNSAT on 44 (structure, subset) pairs |
| V10 objective contract | scalar value ≠ replay evaluation on the ray | UNSAT for 3 slope vectors |
| CONTROL_POLICY_EXISTS | some feasible policy exists (non-vacuity) | SAT on 24/24 |
| CONTROL_TIGHTENED_LATEST | a policy violates a deliberately over-tightened latest start | SAT on 24/24 |

* Solver invocations: 222, with a 60 s timeout each. The longest query took
  22.9 s. **No UNKNOWN answers.**
* The pilot run r2 used a 20 s timeout, and there one V5 query returned
  UNKNOWN. The final timeout was raised before the r3 freeze. The population was
  also diversified, from 12 to 20 distinct structures.
* V8 with symbolic masses is nonlinear (QF_NRA). It returned UNSAT. An UNKNOWN
  answer there would not have been read as a proof.

## Why the controls matter

The two SAT controls show the encoding is not vacuously UNSAT:
* the first shows that a feasible policy exists;
* the second shows that the encoding *can* detect a start-window violation
  when the window is wrong.

## Limits

* The evidence covers fixed small structures, with 2–4 worlds and 4–6
  operations, over bounded parameter boxes.
* V7 is sampled, not symbolic.
* The general theorems rest on the written proofs (`THEORY.md`). The symbolic
  checks are falsification attempts that failed.
