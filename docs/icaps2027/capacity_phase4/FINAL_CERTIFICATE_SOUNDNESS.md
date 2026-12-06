# Final certificate soundness (narrowed T3.12 → T4.1–T4.3) and trust boundary

## Why T3.12 is narrowed

Phase 3 claimed that `capacity_conditioned_check` is sound "relative to T3.1–T3.7", and treated its acceptance as
licence for any downstream use. Two counterexamples, both reproduced in Phase 4, refute that claim for the frozen
implementation:

- **C-13.** A false DEADLINE step turns a valid acquisition certificate into a false infeasibility certificate (W03).
  A replayed original policy meets D, which contradicts it.
- **C-14.** A *valid* EARLIEST certificate, when converted, became an unconditional purchase. This gave the master
  bound 13/2, above OPT = 11/2.

The verifier and the converter have different proof obligations. The final statement keeps them separate.

## Theorem T4.1 (checker soundness)

Assume A1–A7 and A10, and that the trusted base below is correct. Let `verify(problem, cert)` return the scope S for
target kind K. Then:

- **O1.** Every primitive fact in the certificate (MANDATORY, RELEASE, SEP_PERMANENT, DEADLINE on M_w, FLOOR) follows
  from the original model data and the conditioning query.
- **O2.** Every derived fact follows from earlier premises by the rule's obligation in
  `CERTIFICATE_PROOF_OBLIGATIONS.md`. The proof is by induction over the acyclic DAG (T3.5).
- **O3.** If K = PRESENT, then every original policy meeting D + t·d on the core, for t in the certified interval,
  acquires the target identity in the target world.
- **O4.** If K = INFEASIBLE, then no original policy meets D + t·d on the core for t in the interval. So the excluded
  combination is genuinely impossible.

For K ∈ {EARLIEST, LATEST, ORDER, SEP, SEP0}, the conclusion is the stated timing or separation bound *conditional on
the policies meeting D*. It is not a presence statement.

## Theorem T4.2 (converter soundness)

`capacity_joint_master.from_certificate` succeeds only if all of the following hold:

1. The target kind is PRESENT or INFEASIBLE (`CONVERSIONS`).
2. The claim scope equals the kind's scope, and `verify` returns that same scope. A generic "VERIFIED" flag is not
   accepted.
3. The requested interface, if any, matches. INFEASIBLE never becomes an implication; PRESENT never becomes a
   conflict.
4. The optional external query equals the certificate's query exactly.
5. The core is duplicate-free, in range and has finite deadlines.
6. The target world and identity are in range and match the caller's claimed implication.

- **O5.** Under T4.1, every converted constraint preserves every original feasible policy.
  - A conflict "OR_{w ∈ core} T_w ≥ θ_w" holds by O4 and T3.7.
  - An implication "AND_{w ∈ core} T_w < θ_w ⇒ z_{w,o} = 1" holds by O3 and T3.7.

## Theorem T4.3 (master lower-bound soundness)

- **O6.** With floors, Phase 2 X5 closure cuts (valid by Phase 2 X3) and constraints converted under T4.2, the master
  optimum is at most the original optimum, for both the expected objective E[T + λc] and the robust objective max T.
  The proof is T3.8.

The master optimum is the optimum of a relaxation. It is never reported as an original optimum. Exactness is claimed
only where an exact original reference, a replayed policy and a strict-below SMT query agree.

## Obligations not conflated

| Obligation | Established by |
|---|---|
| O1 primitive facts | checker re-reads the original data (no producer code) |
| O2 derived facts | rule matrix and DAG induction |
| O3 purchase implications | PRESENT target, the FORCE / BACKWARD / MANDATORY chain |
| O4 conflicts | INFEASIBLE target, the core equals the coordinates used |
| O5 converted constraints | T4.2 interface restrictions |
| O6 reported bounds | T3.8 and the snapped-cell argument |

## Trust boundary

**Trusted base.** A bug in any of these could invalidate an acceptance:

- Python `fractions.Fraction` arithmetic and the interpreter;
- `CapacityProblem.validate` / `BackboneModel.errors` (model well-formedness, A7);
- `gated_tail_budget_certificate.fingerprint` (model binding);
- `progressive_model.fits` (budget comparison);
- the independent floor recomputation: `capacity_scalar_certificate._floors` and `capacity_expected.floors_of` over
  `capacity_windows.prepare`. FLOOR steps depend on it.

**Not trusted (checked).** The checker re-derives every value, condition and premise kind:

- the producer `capacity_conditioned.Engine`;
- the producer's condition lists, which are removed by `dump`;
- the certificate's claimed values, strictness and core;
- `make_certificate` and cone extraction.

**Shared with the producer.** The checker is written separately from the producer:

- it uses its own `Val`, not the producer's `Aff`;
- it uses its own `distinguishing`, `legal` and `overloaded`.

The floor helpers above are the only shared numerical code. This is a residual independence limitation and must be
stated in the paper.

**Outside the boundary.**

- Original optimality is not established by a certificate. It needs the exact reference plus replay plus the
  strict-below SMT query.
- Scenario-group values (X10) rely on the exact reference. They are not certified by this checker.

## Remaining limitations for the paper

- Soundness is relative to the documented rule set and the two conversions only.
- FLOOR acceptance trusts the independent floor recomputation.
- ENERGETIC and SHAVE steps are point-only.
- Certificates certify necessary conditions, not optimality.
- No human mathematical review has taken place. **Status: HUMAN_REVIEW_PENDING.**
