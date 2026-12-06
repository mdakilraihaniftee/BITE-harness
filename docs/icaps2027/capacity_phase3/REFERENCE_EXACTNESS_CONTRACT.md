# Independent original references: exactness contract

Two independent original-problem references are used.

1. **`capacity_flexible.optimum` (Reference D, Phase 2; repaired by C-3 and C-4).** A per-subtree search over
   event-driven policies.
2. **`capacity_joint_reference.search` (Phase 3).** A joint state-space search over (time, world-support, running set,
   paid set). It supports fixed deadlines, forbid/require constraints on identities, capacity overrides, the modes
   `expected`, `robust`, `mean`, `min_charge` and `slack`, and nondominated frontiers.

Every optimum is extracted as a start table and replayed by `causal_capacity.verify_policy`
(`ORIGINAL_POLICY_FEASIBILITY_VERIFIED`).

## Supported physical semantics

| feature | status |
|---|---|
| flexible launch times of mandatory observations | supported (event-driven epochs; left-shift lemma) |
| shared renewable pools, non-unit demands, several pools | supported |
| actual information availability (completion timing, outcomes, survival) | supported: world supports split exactly when histories differ |
| multiple possible distinguishing observations | supported |
| optional noninformative identities creating dispatch epochs (LOCAL_COMPLETION_EVENT) | supported after C-3 (all legal identities enumerated) |
| TIMED dispatch | exact for regular objectives (left-shift and removal lemmas, Phase 2 FLEXIBLE_ORIGINAL_REFERENCE.md) |
| LOCAL_COMPLETION_EVENT dispatch | exact by construction: the search branches exactly at the semantics' decision epochs |
| INFORMATION_EVENT dispatch, public or world-dependent releases | rejected (`UNSUPPORTED`) |

## Objective modes

| mode | flexible reference | joint reference |
|---|---|---|
| robust (`max_w T_w`) | exact | exact |
| expected `E[T + λc]` | exact | exact |
| mean | exact | exact |
| `affine_charge` (`max T + λE[c]`), lexicographic | **refused** (C-4) | exact via the nondominated frontier (`frontier_objectives`) |
| fixed-deadline minimum expected charge (`min_charge`) | — | exact (FIXED_DEADLINE_CHARGE_REFERENCE.md) |
| fixed-deadline minimum uniform slack (`slack`) | — | exact (used for B4 and for cut validation) |

## Agreement

- **Cross-reference agreement.** On the retained 140 flexible models both references agree on robust and expected
  optima: 140/140 (`repair_flexible`).
- **Limits.** Instances are skipped with status `LIMIT` when `reference_states = 400000` or
  `reference_seconds = 30` is exceeded. They are reported in T16, never counted as exact.

## Strict objective-below queries (SMT side)

`smt_expected_below(problem, v)` encodes "there is a policy with expected objective `< v`" symbolically:

- one encoding per world-history class;
- nonanticipativity as equality of launch decisions before the symbolic distinction time;
- no circular dependence, since the distinction time is defined from the backbone launches only.

Use in V18: at the verified X11 value, the query `objective < X11` must be UNSAT for the bound to be consistent.
Outcomes are in PARAMETER_SYMBOLIC_VERIFICATION.md.

## Remaining limitation

Both references are exponential state-space searches.

- They are exact only within their state and time limits and only for the supported contract.
- They are the comparators that X10 and B4 depend on, so those bounds are not scalable relaxations.
