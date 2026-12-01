# Track D theory: alternative fulfillment and nonanticipative recovery

Scope: a single declaration with finite supported worlds, deterministic declared outcomes per world,
nonnegative additive integer charges against global and per-actor coordinates, alternative routes,
OR-prerequisites, and irreversible charges. Failed operations stay paid and satisfy nothing.
Implementation: `openvlharness/parsec_vl/research/recovery.py`. None of the results below is claimed as
new planning theory. The AND-OR recursion is strong contingent planning (Bertoli et al., IJCAI 2001), and
safe-set admission is standard viability or supervisory control. The contribution these notes support is
the scoped specialisation and the counterexamples used by the experiments.

## Notation

- `P`: paid (and completed) operations. `S`: supported worlds consistent with every revealed label.
- `M`: the model; `c_j(X)`: additive charge of X on coordinate j; `B_j`: the coordinate budget.
- Operation `o` is legal at `(P, S)` if `o ∉ P` and some listed prerequisite alternative lies in P with
  successful labels. Labels of operations in P agree across S by construction, so legality is observable.
- World `w` is satisfied by `P` if every requirement has a route `r ⊆ P` whose labels are all successful in `w`.
- `Viable(P, S)` holds if every world of S is satisfied, or some legal `o` with `c(P ∪ {o}) ≤ B` has
  `Viable(P ∪ {o}, S_k)` for every outcome class `S_k` of `o` on `S`.

## Lemma 1: waiting and one-at-a-time dispatch are without loss for viability

Assume (a) no deadlines, and (b) running work completes with its declared outcome. Then any batch
recovery strategy can be replaced by one that dispatches a single operation at a time and observes in
between, with the same paid set in every world.

*Proof sketch.* Replace a batch `A` by its elements in any order and ignore the intermediate
observations. Prerequisites are monotone in `P`, so each element stays legal. Charges are additive, so
the per-world paid set is unchanged. Extra observations can only refine the support, and a policy may
ignore them. Waiting for running work costs nothing under (a) and reveals labels under (b). ∎

Consequently, admission viability with running work equals viability after that work completes. This
is the abstraction used by the exact reference. It does not hold with deadlines or undeclared outcomes.

## Proposition 2: per-world affordability is necessary, not sufficient

If `Viable(P, S)`, then every `w ∈ S` has a clairvoyant feasible completion from `P`
(the policy's run in `w` is one). The converse fails. In the §94 witness (budget 2; `q` needs `a` or `b`;
A requires `{a, q}`, B requires `{b, q}`), each world individually needs 2 units. Robustly, the first
action must be `a` or `b` (since `q` is illegal at the root), and after `q` reveals the other world,
3 units are needed. Exact solver: INFEASIBLE. Independent bitmask enumerator: False. Per-world check:
FEASIBLE for both worlds.

The analytical population contains four more per-world-feasible but nonviable witnesses:
indistinguishable worlds; a common route that costs more than every clairvoyant route; an
information-dependent route with a fallback; and the three-world progressive `progressive-or`.

## Theorem 3: D1 protected revelation is sufficient (not necessary)

Let `Q` be an observation set such that:
1. `Q \ P` can be ordered so that each element's chosen prerequisites lie in `P` ∪ earlier elements of
   `Q` and succeed in every world of `S`;
2. the label signature of `Q` is injective on `S`;
3. for every `w ∈ S`, a single-world recovery exists from `P ∪ Q`.

Then `Viable(P, S)`.

*Proof sketch.* Dispatch `Q` in the fixed order. Every world takes the same actions, and legality holds
by (1). Afterwards the support is a singleton by (2). Then follow `w`'s own single-world recovery from
(3); its charges include `P ∪ Q`. The resulting tree is nonanticipative, since decisions before revelation
are common and decisions after it condition on the revealed world. ∎

The implementation (`d1_certificate`) builds this tree and passes it to the independent verifier.
On 60 development and 30 analytical instances it was never unsound.

*Not necessary:* `common-route-premium` is robustly viable without any observation. *Necessity fails
when revelation is unprotected:* the §94 family needs a route commitment before `q` can run, and D1
reports NOT_APPLICABLE.

## Proposition 4: certificate restriction is sound when it verifies

Let `K` be a certificate for `(P, S)`. For a dispatched batch `A` with outcome class `S_k`,
`restrict(K, P ∪ A, S_k)` follows `K` and skips any node whose action is already paid, descending into
the child of the known label. Every decision of the restricted tree is a decision of `K` at a history
that is a coarsening of the new history. It is therefore nonanticipative. Legality is preserved because
prerequisites are monotone.

Budgets are **not** preserved in general: `A` may add charges absent from `K`'s path in some world.
The restricted tree is therefore used only after the independent verifier accepts it, which re-checks
budgets, coverage, prerequisites, termination and node supports. Restriction to a smaller support after an
observation, with no new charge, always verifies. Neither fact is new; both are used to keep certificates
valid across events.

## Theorem 5: certified admission controller (inductive soundness)

Assume:
1. the initial state has a verified certificate;
2. every admitted batch is accepted only with a verified certificate for every outcome class;
   otherwise the controller follows its maintained certificate's own action (or waits for running work);
3. real execution stays within the declared outcomes and charges;
4. reservation and certificate installation happen atomically against the current ledger state.

Then every reachable state has a verified certificate. Following it completes the declaration within
budgets in every supported world, in at most `|V|` dispatches.

*Proof sketch.* Induction on events. An admitted batch moves to one of its certified outcome classes.
A certificate action moves to a child of a verified tree, whose subtree verifies for the child's support.
An observation restricts the support, and restriction verifies. Termination holds because each step pays
a new operation. ∎

Outside the assumptions, an undeclared outcome must fail closed. The production fixed-obligation
executor already aborts on `observation_outside_support`. A Track D production contract is not implemented.

## Complexity boundary (known results; no new hardness claimed)

| Setting | Status | Source of argument |
|---|---|---|
| One coordinate, disjoint alternatives per requirement, full revelation, no shared operations | Polynomial: choose the cheapest route per requirement independently per world | additivity |
| Two or more coordinates, disjoint alternatives `(a_i, 0)` or `(0, a_i)`, budgets `(K, K)` | NP-hard (weakly): PARTITION | standard; cf. Kolisch & Drexl on multi-mode feasibility with ≥ 2 nonrenewable resources |
| One coordinate, shared unit-cost operations that each serve several requirements | NP-hard: Hitting Set (operations as elements, requirements as sets of single-operation routes) | standard |
| Nonanticipative viability with progressive observations | Contains the above as single-world special cases; the evaluated solver is exponential in the worst case | strong contingent planning |

The PARTITION reduction gives weak NP-hardness only. Strong NP-hardness is not claimed.

## What remains outside these results

- Durations and renewable contention: viability is duration-free by Lemma 1. Operational value is
  evaluated separately, in a single-worker regime where time and charges are both additive.
- Multiple concurrent declarations (D3): not developed (see the report). With correlated joint
  support, the Cartesian worst-case sum is only a valid conservative bound when supports are independent
  and identities disjoint.
- Undeclared outcomes and costs: no guarantee.
