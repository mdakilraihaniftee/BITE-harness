# Rule-level proof-obligation matrix (repaired checker)

This matrix covers every rule accepted by `capacity_conditioned_check.verify`. "Conditional?" says whether the
conclusion holds for every original policy meeting the conditioning deadlines D (**C**), or for every original policy
(**U**).

All facts are *necessary conditions*. "PRESENT" means acquired: launched and paid in some history compatible with the
world. It does not mean completed.

| Rule | Concludes | Premises (kind, key) | Original data re-read | Side condition checked | Valid when | Conditional? | Enforced in code |
|---|---|---|---|---|---|---|---|
| MANDATORY | PRESENT(w,o) | none | M_w | o ∈ M_w | always | U | yes |
| DEADLINE | LATEST(w,o) = D_w − p_w(o) | PRESENT(w,o) | M_w, D_w, p_w(o) | **o ∈ M_w** (C-13), D_w finite, the deadline coordinate is w | completion of M_w is bounded by D_w | C (core gains w) | yes; rejection `DEADLINE_REQUIRES_MANDATORY_MEMBERSHIP` |
| BACKWARD (presence) | PRESENT(w,j) | PRESENT(w,c) | parents(c) | j ∈ parents(c) | an executed c needs completed parents | as premise | yes |
| BACKWARD (latest) | LATEST(w,j) = L_c − p_w(j) | LATEST(w,c), PRESENT(w,j) | parents(c), p_w(j) | j ∈ parents(c) | c starts by L_c, so j completes by L_c | as premises | yes |
| RELEASE | EARLIEST(w,o) = r_w(o) | none | r_w(o) | release finite | physical release | U | yes |
| PRECEDENCE / GUARD / ADOPTION | EARLIEST(w,o) = E_j + p_w(j) | EARLIEST(w,j) | parents, guards (non-speculative), adopted guards | j is in the allowed set for the rule | o cannot start before j completes | as premise | yes |
| ORDER | ORDER(w,i,j) | PRESENT i, PRESENT j, LATEST i, EARLIEST j | demands, capacities, p_w(j) | some pool has a_i + a_j > k; q_i < e_j + p_w(j) (≤ if e strict); **p_w(i), p_w(j) > 0** (A7) | detectable precedence | C | yes |
| ORDER_EARLIEST | EARLIEST(w,j) = E_i + p_w(i) | ORDER(w,i,j), EARLIEST(w,i) | p_w(i) | keys match | i completes before j | C | yes |
| ORDER_LATEST | LATEST(w,i) = L_j − p_w(i) | ORDER(w,i,j), LATEST(w,j) | p_w(i) | keys match | i completes before j starts | C | yes |
| ORDER_CYCLE | INFEASIBLE | ORDER(w,i,j), ORDER(w,j,i) | — | opposite orders | contradiction | C | yes |
| SEP_PERMANENT | SEP(w,v) = +∞ | none | backbone data | no distinguishing backbone observation | permanent indistinguishability | U | yes |
| SEP_BASE | SEP(w,v) = min_h [max(E_wh,E_vh) + min p] | EARLIEST for each distinguishing h, in w or v | durations, outcomes | one premise per distinguishing h; the value equals the minimum term | T3.2 | as premises | yes |
| SEP_CLOSURE | SEP(w,v) ≥ min(SEP(w,u), SEP(u,v)) | two SEP facts | — | the chain shares exactly one world | ultrametric (T3.3) | as premises | yes |
| FORCE (presence) | PRESENT(w,o) | PRESENT(v,o), LATEST(v,o), SEP(w,v) | — | L_v(o) < SEP (≤ if SEP strict) | T3.4 | C | yes |
| FORCE (latest) | LATEST(w,o) = L_v(o) | as above + PRESENT(w,o) | — | as above | T3.4 | C | yes |
| FORCED_ILLEGAL | INFEASIBLE | as FORCE | legality of o in w | o illegal in w | T3.4 | C | yes |
| BUDGET | INFEASIBLE | PRESENT facts of world w | charges, budget | the charge of the forced set exceeds the budget | irreversible charges are nonnegative | C | yes |
| EMPTY_WINDOW | INFEASIBLE | EARLIEST(w,o), LATEST(w,o) | — | L < E (≤ if E strict) | the window is empty | C | yes |
| FLOOR | INFEASIBLE | none (deadline w) | independently recomputed floors | claimed floor ≤ recomputed floor; D_w < floor | the floor is a valid lower bound | C | yes |
| ENERGETIC | INFEASIBLE | PRESENT/EARLIEST/LATEST facts | capacity of r, demands, durations | overload on recomputed windows; point-only | energetic reasoning | C (t = 0 only) | yes |
| SHAVE | EARLIEST(w,h) (strict) | as ENERGETIC | as ENERGETIC | overload when h starts at or before the claimed value; backbone h; claimed ≥ e | shaving | C (t = 0 only) | yes |

## Global checks

- Schema.
- Model fingerprint, which binds every field of the problem.
- Supported information contract.
- Query (D, direction, side, interval).
- An acyclic id-ordered DAG.
- Kind and key of every premise.
- Recomputed values compared with the claimed values.
- A strict claim must actually be derived.
- Point-only steps only at t = 0.
- The final step must equal the target.
- The declared core must equal exactly the deadline coordinates used.
- The claim scope must equal `SCOPES[target kind]`.

## Conditional versus unconditional facts (Section 46)

**Unconditional (U).** MANDATORY presence, RELEASE earliest starts and permanent separation hold for every original
policy, whatever the deadlines.

**Conditional (C).** Every fact whose cone contains DEADLINE or FLOOR holds only for policies meeting the
deadline coordinates in its core. The core of a certificate is exactly that coordinate set, and the checker enforces
this.

**Implications.**
- A conditional EARLIEST or LATEST fact (for example s_{B,K} ≥ 0 when K executes) is a statement *about* an execution.
  It never implies K ∈ P_B.
- Only PRESENT facts imply acquisition. A PRESENT fact with a non-empty core is the implication
  "D met on the core ⇒ o acquired".

**Conversion matrix.** The campaign stage `checks/conversion_matrix` lists 45 permitted and rejected submissions.

Accepted:
- PRESENT (conditional and unconditional) → IMPLICATION / EXPECTED_MASTER;
- INFEASIBLE (deadline conflict and BUDGET-rule conflict) → CONFLICT / EXPECTED_MASTER.

Rejected, each for its specific reason:
- EARLIEST, LATEST, SEP and ORDER → any interface;
- INFEASIBLE → IMPLICATION;
- PRESENT → CONFLICT;
- a deadline conflict → BUDGET_CONFLICT;
- a mistyped claim;
- an altered external query;
- an altered certificate query on a used coordinate;
- a mismatched core;
- a claimed other identity.

An altered *unused* coordinate leaves a genuinely valid certificate, which is accepted correctly.

## Strict parametric boundaries (Section 48)

`holds()` evaluates affine side conditions on the claimed interval:
- point side, or right side with the slope tie-break;
- a closed right end only when it is finite.

Certificates with point-only steps on a parametric interval are rejected.

The strict-boundary regressions are carried over from Phase 3: tests `test_capacity_phase3.py::*strict*`.

## Conflict cores (Section 49)

The checker requires `core == sorted(deadline coordinates used by DEADLINE/FLOOR steps)`.

The converter additionally rejects:
- duplicate core entries;
- out-of-range core entries;
- core entries with infinite deadlines.

A sufficient core is verified semantically by `validate_cut`: an exact original reference on the TIMED version
checks that no policy satisfies the negation. This ran on all retained cut-validation records of the campaign.

## Master (Section 50)

The master objective adds each identity once per world through z_w, and delays once through T_w. The independent
strict-below SMT query (`smt_strict` stage, 636 queries) verifies on the exact physical model that no original
policy lies strictly below the reference optimum. Master values are never reported as original optima.
