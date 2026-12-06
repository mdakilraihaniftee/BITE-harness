# T3.12 Certificate soundness

## 1. Certificate families and scopes

| scope | object | checker | establishes |
|---|---|---|---|
| ORIGINAL_RESOURCE_ORDER_VERIFIED | conditioned deduction cone | `capacity_conditioned_check.verify` | ORDER for every original policy meeting `D(t)`, `t ∈ I` |
| ORIGINAL_OBSERVATION_EARLIEST_BOUND_VERIFIED | same | same | observation start lower bound |
| CONDITIONED_SEPARATION_LOWER_BOUND_VERIFIED | same | same | `δ^π(w,v) ≥ d` |
| CONDITIONED_ACQUISITION_NECESSITY_VERIFIED | same | same | identity executed in world `w` |
| CONDITIONED_LATEST_START_VERIFIED | same | same | start upper bound |
| JOINT_DEADLINE_CHARGE_CONFLICT_VERIFIED | same (target INFEASIBLE) | same | no original policy meets `D(t)` |
| EXPECTED_RELAXATION_OPTIMUM_VERIFIED | master claim (floors, cuts, value) | `verify_master_claim` (exhaustive) | master optimum, a valid lower bound only |
| EXPECTED_RELAXATION_LOWER_BOUND_VERIFIED | group claim | `verify_group_claim` | packing bound |
| CERTIFIED_RATIONAL_BRACKET | X5 bracket | `verify_bracket` | lower ≤ relaxation optimum ≤ upper, attained upper point |
| ORIGINAL_POLICY_FEASIBILITY_VERIFIED | start table | `causal_capacity.verify_policy` | replayed original upper bound |
| GLOBAL_SCALAR_ROOT_VERIFIED | scalar certificate v2 | `capacity_scalar_certificate.verify` | exact parametric relaxation root |
| HISTORICAL_* | reconciled record | `capacity_history.verify_record` | stored interval consistent with its sources |

The scopes never collapse:

- a relaxation optimum is never reported as an original optimum;
- a lower bound is never reported as exactness;
- a bracket is never reported as an exact infimum.

## 2. What the conditioned checker verifies (independently of the engine's data structures)

`capacity_conditioned_check.verify(problem, cert)` performs the following checks.

1. **Schema.** It checks the schema and loads the wire form: Fractions as strings, infinities as `"inf"`. Stored side
   conditions (`conds`) and `jobs` are dropped and never trusted.
2. **Model binding.** The model fingerprint must equal the fingerprint of the problem supplied by the caller.
   Corruptions of durations, demands, capacities, mandatory sets or budget coordinates are rejected even when
   rehashed, because the caller's problem differs.
3. **Contract.** No public releases and no world-dependent backbone releases.
4. **Re-derivation of every step.** For each step in id order, the checker recomputes the rule's conclusion from
   model data and the cited premises only:
   - each premise id must be **strictly smaller** than the step id (acyclicity);
   - SEP_BASE values must equal one of the recomputed terms and be ≤ all of them;
   - ORDER needs a recomputed incompatible pool and the strict boundary;
   - FORCE needs the strict pre-observation boundary;
   - FLOOR must be ≤ an independent floor, the maximum of the scalar-certificate floors and the expected-hierarchy
     floors;
   - ENERGETIC and SHAVE recompute the overload with the energetic separator and are accepted only at the point
     side with interval `[0,0]`;
   - claimed strictness must be derivable.
5. **Interval.** The checker recomputes the side conditions of each rule as affine functions and checks that the
   claimed interval `I` lies inside the region where all of them hold.
6. **Core and scope.** The declared core must equal the set of deadline coordinates actually read, and the claim
   scope must match the target kind.

**Soundness (relative).** If `verify` accepts, every step is an instance of a rule proved valid (T3.1–T3.7) on the
whole interval, with acyclic premises. By the T3.5 induction, the target holds for every original policy meeting
`D(t)`, `t ∈ I`. Soundness is relative to the written rule proofs and to the correctness of the checker code. The
checker shares the model classes (`BackboneModel`, `CapacityProblem`) and the energetic separator with the
engine; it does not share the engine's rule code or fact store.

## 3. Challenge evidence

- **Corruption suite:** 88 rows (r2 `corruption/results.json`), every row detected.
  - Corruptions are expected REJECTED; controls are expected ACCEPTED.
  - The suite covers:
    - conditioned certificates: wrong separation date, missing distinguishing observation, false common launch,
      invalid order, wrong conditioning subset, wrong strictness, circular dependency, invalid core reduction,
      charge without premise, equality as pre-observation, model changes rehashed, missing actor budget
      coordinate;
    - master claims: false optimum, double-counted delay or expenditure, duplicated charge, wrong threshold;
    - group claims: negative weight, wrong group mass;
    - brackets: wrong width, infeasible upper point;
    - historical records and replays: invalid replay, anticipative replay;
    - scalar §23 attacks (forged 13/3 root and nine mutation classes).
- **Semantic validation.** Every engine cut generated in the confirmatory and retrospective stages, up to 40 per
  model, was also checked against the exact fixed-deadline reference in "slack" mode. The result: no INVALID
  verdict in r2 (T22).
- **Exact optima.** No bound exceeded an exact original optimum in any population (`violations = []` for every
  evaluated row).

## 4. Limitations

- **Checker shares code with the engine.** The checker is written by the same author as the engine and shares the
  model and separator code. A defect in those shared routines would not be caught. The A7 gap is the known instance:
  zero-duration demanding identities are outside the order rule's proof (RESOURCE_ORDER_PROOF.md).
- **Relative soundness.** Soundness is relative to the written proofs, which have not had human review.
- **Master and group checkers re-optimize.** `verify_master_claim` and `verify_group_claim` re-optimize; they
  re-solve rather than check a short proof. Their cost is exponential in the number of worlds.
