# Human mathematical review packet (Sections 69–71)

**Status: HUMAN_REVIEW_PENDING.** No human mathematician has reviewed any proof in this project. The checks run by
automated agents are listed for reference only. None of the following is human review:
- an independent *automated* planner audit;
- symbolic bounded verification;
- exact references and replays;
- regression tests.

## Review order (main-paper theorems first)

| Order | Result | Statement and proof | Est. effort | Priority |
|---|---|---|---|---|
| 1 | LA, MB (least acquisitions, minimum budgets) | FINAL_THEORY.md#la, #mb | 1 h | principal |
| 2 | NF (normal form; check the finite-capacity failure point) | FINAL_THEORY.md#nf; progressive_phase2/NORMAL_FORM_PROOF.md | 2–3 h | principal (publication-critical) |
| 3 | T1 (greatest table, equality semantics) | FINAL_THEORY.md#t1; progressive_phase3/TREE_DEADLINE_AND_FLOOR_PROOFS.md | 1 h | principal |
| 4 | C2 (original start transfer; publication-critical) | FINAL_THEORY.md#c2 | 1 h | lemma |
| 5 | T3.2 (conditioned separation) | FINAL_THEORY.md#t32; capacity_phase3/CONDITIONED_SEPARATION_PROOF.md | 1–2 h | principal |
| 6 | T3.4 (acquisition forcing; strictness) | FINAL_THEORY.md#t34; capacity_phase3/ACQUISITION_FORCING_PROOF.md | 1 h | principal |
| 7 | T3.5 + rule matrix (DEADLINE restricted to M_w) | CERTIFICATE_PROOF_OBLIGATIONS.md | 2 h | supporting |
| 8 | T3.7, T3.8, T4.1–T4.3 (parametric cuts, master validity, snapped-cell argument) | FINAL_THEORY.md#t37, #t38; FINAL_CERTIFICATE_SOUNDNESS.md | 2 h | principal (T3.8) |
| 9 | Theorem P, complexity | capacity_phase2/PARAMETRIC_CANDIDATE_PROOF.md; complexity documents | 3–4 h | supplementary |

## Proof-review questions (Section 71)

1. **NF.** Does the virtual emulation (querying the physical trace at S_i + t − s) preserve *survival* information
   exactly when durations are start-independent? Is guard-safe omission correct for adopted artifacts?
2. **NF.** Is the unit-pool witness (10 → 11) a correct demonstration that NF fails under shared finite capacity?
   Is "C2 by relaxation" the only finite-capacity use?
3. **T1.** At x = δ, observation precedes dispatch, so the launch is not forced. Is the strict condition used
   consistently with the engine's strict flags?
4. **LA/MB.** Is "each physical identity paid once per world" the right accounting for shared purchases across
   worlds that are indistinguishable at launch time?
5. **C2.** Step 2 claims that every backbone observation completes no earlier than its earliest-table completion in
   any original policy. Is induction on the backbone DAG sufficient with invariant releases, positive start-independent
   durations and capacity-induced delays?
6. **T3.2.** Is H_{wv} complete? It includes timing differences observed through survival at s + min(p_w, p_v) and
   outcome differences at completion. Is the common launch time before distinction justified for *every* channel?
7. **T3.4.** May a FORCE-derived PRESENT fact serve as the source presence, given that it holds in every policy
   meeting D?
8. **T3.5.** Does every rule in the matrix enforce exactly its mathematical premise? Pay attention to ORDER (A7),
   SEP_CLOSURE strictness and SHAVE (point-only).
9. **T3.6.** Is the restriction acceptable, or can a global finite value bound be proved?
10. **T3.8.** The snapped-cell argument says the candidate thresholds (value plus open/closed flag) are exact cell
    representatives. Do all conflicts and implication premises evaluate identically on the snapped point?
11. **T4.2.** Are PRESENT → implication and INFEASIBLE → conflict the only sound conversions? Should a LATEST
    certificate ever yield a cut?
12. **Closedness.** Is the multidimensional region closed? It is currently marked open.

## Review template

```text
Result id:
Reviewer (initials only in the internal copy; never in the anonymous package):
Date:
Statement correct as written?           [ ] yes  [ ] no  [ ] with changes:
Proof complete?                         [ ] yes  [ ] gap at step:
Assumptions sufficient and necessary?   [ ] yes  [ ] missing:
Strictness / equality semantics right?  [ ] yes  [ ] issue:
Matches the implementation (checker)?   [ ] yes  [ ] mismatch:
Prior-art concern:
Disposition: ACCEPT / ACCEPT_WITH_CHANGES / REJECT / NEEDS_MORE_TIME
```

Completed templates go into HUMAN_REVIEW_STATUS.md. Only a human author may set a result to REVIEWED.
