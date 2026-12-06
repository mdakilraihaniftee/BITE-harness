# T3.5–T3.6 Iterated information–capacity propagation

Implementation: `capacity_conditioned.Engine.run`, levels A–E (task Section 129 ablation).

## 1. Deduction rules

| rule | statement (valid for every original policy meeting D) | proof |
|---|---|---|
| MANDATORY | `o ∈ M_w ⇒ PRESENT(w,o)` | definition of feasibility |
| DEADLINE | `o ∈ M_w`, `D_w < ∞` ⇒ `LATEST(w,o) ≤ D_w − p_w(o)` | evidence-ready completion |
| BACKWARD | child present with `LATEST ≤ x` ⇒ parent present, `LATEST ≤ x − p(parent)` | precedence |
| RELEASE / PRECEDENCE / GUARD / ADOPTION | forward earliest starts | precedence, guards, releases |
| ORDER, ORDER_EARLIEST, ORDER_LATEST, ORDER_CYCLE | T3.1 | RESOURCE_ORDER_PROOF.md |
| SEP_BASE, SEP_PERMANENT | T3.2 | CONDITIONED_SEPARATION_PROOF.md |
| SEP_CLOSURE | T3.3 | CONDITIONED_SEPARATION_PROOF.md |
| FORCE, FORCED_ILLEGAL | T3.4 | ACQUISITION_FORCING_PROOF.md |
| BUDGET | present set violates the vector budget | T3.4 |
| EMPTY_WINDOW | `LATEST < EARLIEST` (`≤` when strict) | definition |
| FLOOR | `D_w <` independent capacity floor `f_w` | Phase 1/2 floors (min of two independent computations) |
| ENERGETIC | complete energetic overload of the present windows on a pool | Phase 2 complete separator; point-only |
| SHAVE | `q_h := a` overloads ⇒ `EARLIEST(w,h) > a` | shaving: if `s_h ≤ a`, then windows with `q_h = a` are respected, which contradicts the overload |

## 2. Levels

| level | content |
|---|---|
| A | normalized separation `SEP0` (earliest starts from precedence and releases only) and normalized forcing |
| B | A plus resource-order window propagation; information bounds unchanged |
| C | B plus conditioned separation, used only to tighten the latest starts of *already present* identities |
| D | B plus conditioned separation forcing *new* acquisitions (one pass) |
| E | D iterated (at most 20 rounds) plus SEP_CLOSURE and energetic SHAVE |

## 3. Theorem T3.5 (soundness of the iteration)

**Invariant.** After every rule application, every stored fact is valid for `D`. The run returns INFEASIBLE only if
no original policy meets `D`.

**Proof.** By induction on fact ids.

- The base facts (MANDATORY, DEADLINE, RELEASE) are valid by definition.
- Each rule's conclusion is valid whenever its premises are valid and its side condition holds. This is the
  statement of T3.1–T3.4 and the definitions above.
- A rule only cites premises already stored, i.e. with smaller ids.
- Selecting the "best" value is not a premise. A weaker valid fact is never used to claim a stronger one, because
  every stored value is itself the conclusion of a rule.
- Parametric mode adds affine side conditions. On the interval where all side conditions of a cone hold,
  every fact of the cone is valid at `D + t·d` by the same induction applied pointwise in `t`. ∎

**Acyclic dependency structure.**

- Premise ids are strictly smaller than the conclusion id, so every proof is a DAG (a cone).
- The checker re-derives each step from model data and refuses any premise id ≥ the step id.
- Hence "an acquisition justifies the delay that justifies the acquisition" cannot be expressed.

**Information–capacity feedback.** Levels D/E realise a genuine feedback loop, in this direction:

1. a deadline (or a forced latest start) creates a resource order (T3.1);
2. the order delays an observation's earliest start;
3. the delay raises the separation (T3.2);
4. the higher separation forces an additional irreversible acquisition (T3.4);
5. the new present identity enters the resource windows of its world and can create *new orders* in the next
   round.

Witness W18 (feedback chain) needs a second round: `LD < OPT = LE = 22/3`.

**Is this more than disjunctive scheduling?**

- Steps 1 and 5 are classical (T3.1).
- Steps 3 and 4, and their composition with 1 and 2, use the nonanticipativity structure: the common causal
  launch and the strict pre-observation boundary. These have no counterpart in deterministic disjunctive
  reasoning.
- The literature search did not identify an equivalent propagation rule (LITERATURE_MATRIX.md). The closest prior
  art is conditional nonanticipativity in decision-dependent stochastic programming, which is enforced by MILP
  disjunctions rather than derived as a propagation rule.

## 4. Proposition T3.6 (finite convergence)

Assume rational durations, releases and deadlines. The level-E iteration without the round cap then reaches a
fixed point, or INFEASIBLE, after finitely many rounds.

**Proof sketch** (complete argument; needs human review).

1. **Monotone fact families.**
   - PRESENT facts are monotone, at most `|W|·|O|`. ORDER facts are monotone, at most `|W|·|O|²`.
   - EARLIEST values only increase and LATEST values only decrease (`stronger_lower` / `stronger_upper`). Each
     strictness flag can change at most once per value.
2. **Values live on one lattice.** Let `L` be the lcm of the denominators of all durations, releases and finite
   deadlines. Every LATEST value is a finite deadline minus a sum of durations, hence a multiple of `1/L`. Every
   EARLIEST value is a release plus a sum of durations, or a SHAVE value `e_j + p_j` built from such values; it
   is also a multiple of `1/L`.
3. **Values are bounded.**
   - An EARLIEST value exceeding the LATEST value of the same identity triggers EMPTY_WINDOW and stops.
   - Identities without a LATEST value can be raised only through orders or shaving, and both need a finite
     LATEST of another present identity. Earliest values therefore stay below `max finite D + Σ_o max_w p_w(o)`.
   - SEP values are EARLIEST values plus durations, or `+∞` (SEP_PERMANENT).
4. **Conclusion.** Each family takes finitely many values on a bounded lattice, every non-final round strictly
   improves at least one fact, and so the number of rounds is finite. ∎

**Bound.** The bound is pseudo-polynomial: roughly the number of lattice points times the number of facts. It is
not polynomial.

**Round cap.** The implementation caps level E at 20 rounds. Truncation only omits facts, so it is sound. The
observed number of rounds is in `mechanism_*.E.rounds` (T08/T20). No recorded r2 run hit the cap.

- The maximum recorded level-E round count is 6 (interaction); it is 5 for tiny and broad and 4 for witnesses, gaps,
  flexible and development.
- These counts are the engine runs recorded at the X5 and LE points.
- Engine calls inside the master's cut loop do not record their rounds individually. For those calls the claim rests
  on the recorded points only.
