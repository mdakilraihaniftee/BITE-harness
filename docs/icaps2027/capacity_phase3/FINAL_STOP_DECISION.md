# Final stopping decision (task Sections 212–215)

## Classification

```text
STOP_NEW_METHODS_REPAIR_AND_VERIFY_ONLY
```

Phase 4 develops no new method, relaxation, population or benchmark campaign. It performs:

1. **Two small, precisely specified repairs:** the A7 guard in the engine and checker, and a cooperative time
   limit in the X10 group reference (C-11). One re-run of the frozen pipeline into a new run directory covers both.
2. **Verification:** independent human proof review, clean-room reproduction, and a final literature check.
3. **Consolidation:** a narrowed manuscript.

## Why not the other classifications

| classification | rejected because |
|---|---|
| MAJOR_UNRESOLVED_CORRECTNESS_REPAIR_REQUIRED | No known false acceptance remains. C-1…C-10 are repaired with regressions; 88/88 corruptions are detected; 0 violations against exact optima; 0 INVALID cuts out of 479 validated. The open items are the A7 guard (an *unenforced assumption* with 0 violating models) and C-11 (a termination defect that cannot produce an invalid bound). Neither is an observed false acceptance. |
| STOP_BROAD_DEVELOPMENT_AND_CONSOLIDATE | §213 describes a phase that established *primarily* established machinery. That is not the case here. The forcing mechanism (T3.4/T3.7) is valid, has no equivalent in the targeted search, and accounts for most of the confirmatory gains. The phase still requires a concrete repair-and-verify step, not only consolidation. |
| ALLOW_ONE_NARROW_PROOF_EXTENSION | No candidate meets §214. CJ3.1 (finite conditioned candidates) has no proof progress, and CJ3.2 (packing cut) would be a new method. |
| ALLOW_ONE_TARGETED_CONFIRMATORY_STUDY | The preregistered confirmatory evaluation is complete: 318 fresh models, exact references on all of them. Another study would only add population breadth, which is a dilution risk, not a decision-relevant test. |

## Evidence against the §212 criteria

| criterion | evidence |
|---|---|
| Is the strongest theorem valid? | T3.2, T3.4 and T3.7 have complete written proofs. Independent checks: 0 violations in 318 confirmatory + 217 other distinct models with exact optima (140 flexible, 48 development, 29 witnesses); 479/479 cuts confirmed by the exact reference; symbolic V11–V17 UNSAT on bounded structures. **No human review.** |
| Is it differentiated? | T3.1 is classical and X10 is scenario grouping; neither is claimed. T3.2-with-capacity, T3.4 and T3.7: NONE FOUND in a targeted, non-exhaustive search (Gate G PARTIAL). |
| Does it address the diagnosed gaps? | Population C: 12/29 closed by the mechanism alone, but all 12 come from one topology family. Confirmatory: 88/106 closed or material with X11, 68/106 relaxation-only, 29/106 with X7 alone. |
| Is the cost justified? | LE median 8 ms; 90th percentile 56 ms; certificates verified independently. |
| Are the remaining issues proofs and presentation? | Yes. Open gaps are packing (outside the mechanism by design) and multi-point forcing, both stated as limitations. Every remaining publication blocker is review or verification. |
| Would more development strengthen or dilute? | Dilute. LB and LC never help, SEP_CLOSURE never changes a value, and the supporting populations show no material gain: one historical interval is narrowed by about 1%, PSPLIB never exceeds the retained Phase 2 bounds, and six historical models were not evaluated (C-11). These signal diminishing returns for further propagation rules. |
| Are diminishing returns evident? | Yes. LE > LD on only 16/318, and the robust path closes 1/6 retained robust gaps. |

## §169 hard stopping rule

The phase did **not** establish only ordinary propagation, generic grouping or reference search.

- Every confirmatory improvement over X6 starts at level D or above, the forcing levels.
- LB never improves X6.
- X10 uses proper subsets only.

The rule's second clause applies: *a valid differentiated theorem was established but historical improvements
remain weak, so the theorem is retained and the applicability boundary reported.* Further major theoretical
development is not justified.
