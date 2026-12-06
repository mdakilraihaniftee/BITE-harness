# Independent flexible shared-capacity original references

## Why Phase 1's comparator was insufficient

The Phase 1 exact comparator (`capacity_reference.fixed_physical`) fixes the
observation backbone at its normalized dates. So it applies only to
**dedicated** backbones under the timed contract. When observations share a pool
with residual work, the observation dates themselves are decisions: delaying an
observation can free capacity but delays information. Every Population D model
shares its observation pool with residual work, and `fixed_physical` rejects all
140 of them (`UNSUPPORTED`).

## Reference D: exhaustive event-policy search

Implementation: `capacity_flexible.optimum`.

* **State:** the time, the compatible support (the worlds not yet
  distinguished), the launch dates and the observed outcomes.
* **Decision:** one batch of launches common to the whole support. The batch must
  be eligible:
  * parents complete;
  * required parents succeeded;
  * guards not contradicted;
  * non-speculative identities observed;
  * adoption honoured.
  It must also fit the cumulative capacity **in every world of the support**,
  because durations differ between worlds, and keep every world's irreversible
  budget feasible (all launches are charged).
* **Transition:** advance to the next physical event: the earliest completion
  in any compatible world, or a release. Split the support by what each world
  actually observes at that instant (its own completions and outcomes). Under
  `LOCAL_COMPLETION_EVENT`, a world may launch only at time 0 and at its own
  completion epochs.
* **Value:** robust, affine-charge or lexicographic objectives combine children
  by max (and add their charge). Expected and mean objectives combine by
  mass-weighted sum. Deadline queries use the maximum slack.
* **No circular information:** separation is never an input. The support splits
  only when simulated completions differ, so nonanticipativity holds by
  construction and needs no constraint that mentions separation dates.

**Event-driven dominance lemma (TIMED, regular objectives).** Some optimal policy
launches only at time 0, at releases, and at completion epochs of its
compatible support.

*Proof sketch.*
1. Take the earliest launch at a non-epoch time `t'` within support `S`. Let
   `t < t'` be the last epoch of `S`.
2. On `[t, t')` no world of `S` completes anything, and no other launch occurs
   (by the choice of the earliest one). So the load on `[t, t')` equals the load
   just before `t'`, which plus the job's demand fits the capacity.
3. Shifting the launch to `t` therefore keeps every world's cumulative profile
   feasible. Information, guards and eligibility are unchanged, because nothing
   is observed in `(t, t')`. Budgets are unchanged.
4. Completion times do not increase. Information may arrive earlier, which a
   TIMED continuation can ignore by keeping its previous dates.
5. Repeat with a lexicographic potential. ∎

**Output.** The optimal policy is extracted as a start table and replayed by the
independent original verifier, `causal_capacity.verify_policy`, which never calls
the search. Its objective must equal the search value, and an assertion guards
this. It never fired.

Unsupported inputs are rejected:
* `INFORMATION_EVENT` dispatch;
* public releases;
* world-dependent releases.

## Reference A: flexible exact-real SMT

`capacity_reference.symbolic_physical(..., flexible=True)` is a QF_LRA encoding
with real start variables, presence Booleans, cumulative constraints and pairwise
nonanticipativity, solved by libz3. For each model's robust optimum `v`, Reference
A must report:
* **SAT** at the optimal completion vector;
* **UNSAT** at `D = (v − 1/1000)·1`.

## Results (r3, `tables/T12_flexible_reference`)

* 140 tiny models, of which 70 are sampled and 70 structured, all with shared
  observation pools.
* Reference D solved all 140 robust and all 140 expected problems exactly.
* Reference A was consistent on all 140: SAT at the optimum, UNSAT just below it.
* Cross-check on dedicated timed models: Reference D equals the Phase 1 CP-SAT
  comparator on 56/56 Phase 1 tiny models (Audit F). In development, 112/112
  agreed on the first 120 Phase 1 tiny models.
* No lower bound exceeded an exact optimum:
  * Phase 1 combined;
  * W0–W3 roots;
  * X0–X6.
* No policy upper bound fell below an exact optimum.

## Limits

Reference D is exhaustive and exponential. It is used for 2–4 worlds and at most
7 operations. On the development and fresh models it is attempted only when
`m ≤ 3` and `N ≤ 7`, with a 20 s and 200,000-state limit. Any limit is reported
as `LIMIT`, never as an optimum.
