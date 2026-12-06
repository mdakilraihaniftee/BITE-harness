# Conflict-guided causal policy realization (Part XV)

Implementation: `capacity_realization.py`.

## Mechanism

Static proof information is turned into a priority table, and the existing
causal dispatcher (`causal_capacity.choose`) consults it. Every online decision
still depends only on the compatible support and the actual physical
observations. So each candidate is a complete, observation-contingent, causal
policy.

| Variant | Guidance |
|---|---|
| A (deadline adjustment) | W3 latest starts at the robust root ray `D = t*·1` |
| C (conflict-aware priorities) | W3 latest starts at the X5 master deadline point |
| E (bounded selection) | minimum over the A/C variants × dispatch orders, at most 5 candidates |

Two mechanisms are not implemented: B (observation reordering) and D (tied
repair). This is stated as a limitation.

## Matched comparison

* **Baseline:** the five Phase 1 dispatch orders (protected, mandatory,
  critical, latest, informed), using normalized W2 latest starts at the
  physical floors.
* **Guided:** at most five candidates.

Both sets are replayed by the independent original verifier,
`causal_capacity.verify_policy`. The reported upper bound for each set is its
minimum verified objective. Choosing the best of finitely many complete
policies before execution is itself a causal policy.

## Results (r3)

| Population | Objective | Guided better | Equal | Guided worse |
|---|---|---:|---:|---:|
| fresh (183 feasible) | robust | 5 | 164 | 14 |
| fresh (183 feasible) | expected | 17 | 142 | 24 |
| development (48) | robust | 0 | 47 | 1 |
| development (48) | expected | 2 | 40 | 6 |
| historical (348) | primary | 8 | — | 24 |

* **Historical upper improvements.** We combine the guided candidates with the
  baseline and the reconciled stored policy. The combined upper bound strictly
  improves the strongest previous stored upper bound in 7 of the 348 records.
  None of these 7 becomes exact.

  | Record | Old interval | New upper |
  |---|---|---|
  | pub-heldout-036 | [32197/5, 70469/10] | 68733/10 |
  | pub-heldout-083 | [17629/2, 9322] | 9006 |
  | pub-heldout-091 | [18181/2, 9629] | 9375 |
  | pub-heldout-099 | [8990, 9541] | 9229 |
  | pub-heldout-203 | [18317/2, 9798] | 9371 |
  | pub-heldout-211 | [17925/2, 9413] | 8992, gap 901/2 → 59/2 |
  | pub-heldout-219 | [9062, 9561] | 9291 |

* **Fresh expected gap closure.** The expected-objective gap closes in 87 of the
  183 feasible fresh models, against 74 in Phase 1. Both bound sides contribute:
  lower-bound gains come from X2–X6, and upper-bound gains come from the guided
  candidates.

## Interpretation (negative as well as positive)

Guidance is **not uniformly better**. On the matched candidate budget, the
guided set loses more often than it wins in every population. The value comes
from the *union* of candidate sets, which costs about twice the dispatch work.

We do not claim that relaxation-derived priorities are a better heuristic. The
claim is narrower: they supply structurally different policies that sometimes
close gaps the baseline orders cannot.
