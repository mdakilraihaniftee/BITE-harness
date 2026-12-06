# Additional Phase 3: information–capacity–charge theory (overview)

This file fixes the model, semantics and notation used by every Phase 3 proof and indexes the results.
The proofs are in the files named in the index. The theorem status vocabulary is the one in
THEOREM_REGISTER.md:

- THEOREM: complete written proof;
- PROPOSITION: complete proof, narrower statement;
- BOUNDED_VERIFICATION: exhaustive or symbolic checks on finite families only;
- CONJECTURE;
- REFUTED.

No result in this file has had independent human mathematical review (see PHASE4_HANDOFF.md).

## 1. Original model (the "physical" or "original" problem)

A capacity model `(G, k, a, dispatch)` consists of the following.

- **Worlds.** A finite set `W` with probabilities `p_w > 0`, `Σ p_w = 1`.
- **Identities.** Operation identities `o ∈ O`. Each has a world-specific duration `p_w(o) ≥ 0` (rational), an
  outcome label `out_w(o)`, a release `r_w(o)` (or "never"), parents (physical predecessors), an optional guard
  (artifact adoption), and a charge vector `c(o) ≥ 0`.
- **Backbone and mandatory sets.** The backbone `B ⊆ O` consists of the observations. Each world `w` has a
  mandatory set `M_w ⊇ B`.
- **Renewable pools.** Pools `r` have capacity `k_r`; identity `o` demands `a_{o r}` while it runs.
- **Budget.** An optional per-world irreversible budget vector `β`; a world's present set `P_w` must satisfy
  `c(P_w) ≤ β`.
- **Dispatch.** Either
  - `TIMED`: decisions at any rational time, using everything observed at times `≤ t`; or
  - `LOCAL_COMPLETION_EVENT`: decisions only at time 0 and at the world's own completion epochs.

A **policy** `π` is nonanticipative: two worlds whose observation histories agree up to time `t` receive the same
launches at times `≤ t`. Under the post-observation convention, an observation completing at `t` is usable at
`t`. A policy launches identities, respects precedence, guards and releases, never exceeds `k_r` on any pool in
any world, and executes every `o ∈ M_w` in world `w`. Then:

- `P_w(π)` is the set of identities executed in `w`;
- `T_w(π)` is the evidence-ready completion: the completion of the last mandatory identity of `w`;
- the expected objective is `F(π) = Σ_w p_w (T_w(π) + λ c(P_w(π)))`, with `λ` the model penalty;
- the robust objective is `max_w T_w(π)`.

**Supported information contract (assumption A1–A6, ASSUMPTION_LEDGER.md).**

- Backbone durations and outcomes do not depend on start times.
- Discretionary (non-backbone) identities are noninformative.
- Releases of backbone identities are world-invariant.
- There are no public releases.

The engine and checker reject every model outside this contract (`UNSUPPORTED_*`).

**First distinction.** `δ^π(w,v)` is the first time at which the observation histories of `w` and `v` differ under
`π` (`+∞` if never). Before `δ^π(w,v)` the two worlds receive identical launches.

## 2. Conditioning queries and facts

A conditioning query is a deadline vector `D ∈ (ℚ ∪ {+∞})^W`. A policy *meets* `D` when `T_w(π) ≤ D_w` for every
`w`. A fact is **valid for D** when it holds for every original feasible policy that meets `D`. The engine derives
the following facts:

| fact | meaning (for every policy meeting D) |
|---|---|
| `PRESENT(w,o)` | `o ∈ P_w(π)` |
| `LATEST(w,o) ≤ x` | `s_{w,o}(π) ≤ x` |
| `EARLIEST(w,o) ≥ e` (or `> e`) | `s_{w,o}(π) ≥ e` (resp. `> e`) whenever `o` is executed in `w` |
| `ORDER(w,i,j)` | in `w`, `i` completes no later than `j` starts |
| `SEP(w,v) ≥ d` (or `> d`) | `δ^π(w,v) ≥ d` (resp. `> d`) |
| `INFEASIBLE` | no original policy meets `D` |

## 3. Index of Phase 3 results

| id | result | status | proof |
|---|---|---|---|
| T3.1 | Resource-order deduction (classical detectable precedence, restated for original policies meeting D) | THEOREM (not new) | RESOURCE_ORDER_PROOF.md |
| T3.2 | Conditioned separation lower bound (common causal launch of the first distinguishing observation) | THEOREM | CONDITIONED_SEPARATION_PROOF.md |
| T3.3 | Progressive closure `SEP(w,v) ≥ min(SEP(w,u), SEP(u,v))` | THEOREM | CONDITIONED_SEPARATION_PROOF.md §4 |
| T3.4 | Resource-induced acquisition forcing (strict boundary; equality is post-observation) | THEOREM | ACQUISITION_FORCING_PROOF.md |
| T3.5 | Soundness of the iterated information–capacity propagation (inductive invariant, acyclic proof DAG) | THEOREM | INFORMATION_CAPACITY_FEEDBACK.md |
| T3.6 | Finite convergence of the level-E iteration (rational data) | PROPOSITION | INFORMATION_CAPACITY_FEEDBACK.md §4 |
| T3.7 | Parametric deadline–acquisition implications and deadline–charge conflicts | THEOREM | JOINT_DEADLINE_CHARGE_THEORY.md |
| T3.8 | The Phase 3 expected master is a necessary relaxation (`X7…X9 ≤ OPT`) | THEOREM | EXPECTED_COUPLING_RELAXATION.md |
| T3.9 | Restricted-support scenario-group packing (`X10 ≤ OPT`), baseline-subtracted form | THEOREM (specialization of known grouping bounds) | SCENARIO_GROUP_BOUNDS.md |
| T3.10 | Three-operation witness: `X6 = 6 < OPT = 19/3`, and `LD = LE = 19/3` | THEOREM (analytical) | ANALYTICAL_WITNESSES.md |
| T3.11 | λ-transition of the witness at `λ = 1/2` | THEOREM (analytical) | ANALYTICAL_WITNESSES.md §2 |
| T3.12 | Certificate soundness of `capacity_conditioned_check` relative to T3.1–T3.7 | THEOREM (relative to rules) | CERTIFICATE_SOUNDNESS.md |
| T3.13 | Complexity of one propagation round; pseudo-polynomial round bound | PROPOSITION | COMPLEXITY.md |
| N3.1 | Observation delay does not imply additional acquisition (W02) | counterexample | ANALYTICAL_WITNESSES.md |
| N3.2 | Deadline-only pair coupling misses the charge coupling (W24) | counterexample | ANALYTICAL_WITNESSES.md |
| N3.3 | Strict local-event dispatch: optional zero-charge identities create dispatch epochs (W22) | counterexample (C-3) | PHASE2_CORRECTNESS_REPAIRS.md |
| N3.4 | Nonpreemptive packing obstruction not captured by acquisition reasoning (W25) | counterexample | ANALYTICAL_WITNESSES.md |
| N3.5 | Ambiguous resource order: no single deduction certifies the forced purchase (W23/W23b) | counterexample | ANALYTICAL_WITNESSES.md |
| O3.1 | Exactness of `LE` (complete for the expected relaxation hierarchy) | REFUTED (W18 needs E; W23 needs groups; flex gaps remain) | GAP_DIAGNOSIS.md |

## 4. Relationship to earlier results

- **Observe early, commit late.** This normal form (original Phase 3) says that some optimal *normalized* policy runs
  the backbone at its earliest dates and commits residual identities at the greatest deadline table
  `q_wo(D) = min{D_v − ℓ_v(o) : D_v − ℓ_v(o) < δ(w,v)}`.
  - T3.2–T3.4 replace the *normalized* separation `δ(w,v)` by a lower bound on the *physical* separation of every
    original policy meeting `D`.
  - Because capacity can delay observations, the physical separation can be strictly later
    (W01: 1 → 3 at `D = (3,4)`). The commit-late table then forces strictly more identities: K enters `P_B`.
- **Start-window transfer.** Additional Phase 1 transfers start windows to the original shared-capacity problem.
  T3.4 is the converse feedback: resource contention transfers back into information timing and hence into
  irreversible acquisition.
- **Theorem P.** Theorem P (Phase 2: attainment of the exact parametric relaxation root along deadline rays) is used
  unchanged. Its premises concern the *normalized* windows relaxation `R`; the Phase 3 engine is not part of `R`.
  Parametric Phase 3 statements (T3.7) carry their own interval proofs.
