# Theorem register (Additional Phase 2)

The machine-readable copy is `theorem-register.json` in the run directory. No
entry has had human mathematical review.

| ID | Statement (short) | Status | Proof | Independent evidence | Prior art |
|---|---|---|---|---|---|
| C1 | Single objective contract; expected and mean carry no scalar parameters | PROVED (by construction) | OBJECTIVE_CONTRACT_REPAIR | Audit A; V10 UNSAT on 3; 12 corruptions rejected | — |
| L0 | ω is a valid minimum occupation | ESTABLISHED | INTERVAL_COMPLETENESS_PROOF | V4 UNSAT | Erschler–Lopez; BLN |
| LR | The excess supremum is attained at an arrangement vertex | PROVED | INTERVAL_COMPLETENESS_PROOF | reference = production on 80 + 300 cases | standard arrangement argument |
| LC | O1/O2 sweep completeness, rational data | PROVED (families ESTABLISHED) | INTERVAL_COMPLETENESS_PROOF | Audit C: 0 disagreements | BLN; Derrien–Petit |
| W | Validity and nesting of W0–W3 | PROVED | ORIGINAL_WINDOW_STRENGTHENING | V1, V2, V3, V5 UNSAT on 24 structures; controls SAT | Phase 1 Fact F (own); CSTN propagation (temporal analogue) |
| P1 | Scalar root lower-bounds every original policy | PROVED | PARAMETRIC_INFORMATION_CAPACITY | no violation in 140 exact + 348 historical | Carlier et al. 2025 (uniform shift) |
| P2 | Scalar monotonicity | PROVED | idem | V6 UNSAT on 24 | — |
| P3 | Right-continuity and attainment | PROVED | idem | S2 = S4 on 240 | — |
| P4 | Finite candidate set `{t0} ∪ Θ ∪ Ω ∪ Z` | PROVED | PARAMETRIC_CANDIDATE_PROOF | V7 144/144; S4 on 240 | Carlier et al. 2025 (narrower setting) |
| P-H | Heterogeneous positive slopes | PROVED | idem | 90/120 heterogeneous, negative or rational rays | none found |
| P-W | Weighted and lexicographic scalar optima | PROVED | idem | 80 weighted certificates (Audit A) | — |
| P-C | Horizon-independent polynomial time | PROVED | PARAMETRIC_COMPLEXITY | scaling up to 64 worlds, root ≤ 0.133 s | — |
| P-X | Smaller candidate sets suffice | **REFUTED** | T08 ablation | 9 and 4 misses out of 120 | — |
| SC | Global scalar certificate soundness | PROVED | CERTIFICATE_SOUNDNESS | 351 verified; 604 mutations and 10 corruptions rejected | none found |
| XT/XM/XC | Completion feasibility, upward closure, strict cuts | PROVED | EXPECTED_RELAXATION_PROOF | V6, V9 | CSTN labelled conflicts (temporal analogue) |
| X2 | Robust lift (repaired) | PROVED | idem | no violation | Phase 1 |
| X3 | Subset lift and core reduction | PROVED | idem | V8 (LRA and NRA), V9 UNSAT on 44 | none found; Stork's warning addressed |
| X4 | Multi-conflict cover without double counting | PROVED | idem | 140 exact | — |
| X5 | Cut-generation iterates are valid; exactness by status | PROVED (validity) | idem | 161 exact / 22 stalled (fresh) | — |
| X6 | Threshold-cell charge bound | PROVED | idem | 140 exact expected | — |
| LD | Event-driven dominance (TIMED, regular) | PROVED (sketch) | FLEXIBLE_ORIGINAL_REFERENCE | Reference D = CP-SAT 56/56; = SMT 140/140 | classical left-shift dominance |
| C-W4 | W4 strictly dominates W3 | CONJECTURE (untested) | — | — | edge-finding |
| C-X5 | Sufficient condition for X5 exactness | CONJECTURE | — | — | — |
