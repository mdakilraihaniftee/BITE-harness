# Requirements acceptance (task Gates A–I and deliverables)

**Verdicts:**
* **PASS**: met with evidence;
* **PASS (scoped)**: met within a declared scope;
* **WEAK**: valid but empirically weak;
* **NEGATIVE**: evaluated and failed;
* **NOT DONE**: not implemented.

The machine-readable copy is `REQUIREMENTS_ACCEPTANCE.json` in the run
directory.

## Gates

| Gate | Criterion | Verdict | Evidence |
|---|---|---|---|
| A | 53-vs-3 false bound rejected | PASS | regression; Audit A; counterexample preserved |
| A | Objective fields consistently validated | PASS | 7 + 5 corruptions; 5-mode route consistency; V10 |
| A | Known value and replayed policy separated | PASS | `historical-evidence-v2` schema |
| A | All 348 classifications reconciled | PASS | Audit B 348/348 |
| A | Status and objective corruptions rejected | PASS | Audit H 10/10; 604 mutations |
| B | Five-job witness detected | PASS | overload 1 on [8, 12) |
| B | Characterization proved or attributed | PASS | Lemma C proved; BLN and Derrien–Petit attributed |
| B | Agrees with independent reference | PASS | 80 + 300, 0 disagreements |
| B | Rational and degenerate cases | PASS | exact `Fraction`; rational kind in Population B |
| B | Energetic completeness vs resource feasibility distinguished | PASS | stated in COMPLETE_ENERGETIC_SEPARATOR |
| C | Validity of forced and original windows | PASS | Theorem W; V1, V2, V3, V5 |
| C | Dominance over coarse windows | PASS (proof) / WEAK (empirical) | W2 > W1: 6/120 C, 0 elsewhere |
| C | Strict improvement over complete ordinary energetic reasoning | PASS | W1/W2 > W0: 39/192 fresh |
| C | Outside constructed families | PASS | fresh robust gains 8/8 sampled |
| C | Overhead | PASS | W3 root median 0.005 s |
| C | Remaining counterexamples | reported | W3 > W2 rare; 6 robust gaps |
| D | Scalar characterization complete | PASS (scoped: scalar rays) | Theorem P4 |
| D | Forcing changes and latest-window transitions | PASS | thresholds and window roots in the candidate set |
| D | Energetic crossings justified | PASS | P4 proof; 4/120 misses without them |
| D | Equality boundaries | PASS | strict inequality; P3 |
| D | Independent references agree | PASS | S2 = S4 240/240 |
| D | Global proofs of relaxation optima | PASS | 351 certificates |
| D | Original lower-bound validity | PASS | P1; no violations |
| D | Heterogeneous slopes | PASS (proved, not extrapolated) | P-H; 90/120 tested |
| E | Conflict validity and core reduction | PASS | X-C; V9 |
| E | Multiple conflicts without double counting | PASS | X4 cover |
| E | Expenditure integration | PASS | X6 cells |
| E | Improvement over the robust-to-expected lift | PASS | X3 > X2 22/183; X6 > Phase 1 41/183 |
| E | Historical applicability | NEGATIVE | 0/348 above the reconciled lower bound |
| E | Complexity and scope | reported | X5/X6 not polynomial; 22 stalled |
| F | Flexible observation and shared resources | PASS | Reference D; 140 shared-pool models |
| F | Nonanticipativity, survival and timing | PASS | support splitting on events |
| F | Capacity and budgets; physical replay | PASS | per-world capacity; independent replay |
| F | Exact vs brackets; coverage | PASS (scoped) | 372 exact; 0 limits; 194 not attempted (out of scope) |
| F | Unsupported features | PASS | Audit G |
| G | Diverse fresh structures | PASS | 171 distinct of 192 |
| G | Strong baselines | PASS | Phase 1 best, E0–E3, W0/W1, CP |
| G | Historical interval improvements | WEAK | 7 upper, 0 lower |
| G | Previously unresolved optima | PASS (via reconciliation) | 4 new |
| G | External overlays | NEGATIVE / WEAK | 1/48 each |
| G | Excluding constructed families | PASS | split in T19 |
| G | Cost and negative findings | PASS | Q and R sections of the report |
| H | Originality classified | PASS | LITERATURE_MATRIX; separator = prior art |
| I | Targeted tests | PASS | 49 passed |
| I | Full retained regression | PASS | 642 passed |
| I | Branch-wide checks | PASS | 1406 passed + 451 subtests; compile; `bash -n` |
| I | Independent audit | PASS | A–H |
| I | Certificate corruption tests | PASS | 604 + 10 |
| I | Prior evidence preserved | PASS | r1 and r2 retained; Phase 1 untouched; counterexamples kept |
| I | Clean extraction | PASS | `delivery/CLEAN_EXTRACTION.json`: preregistration sha reproduced, rows identical |
| I | Tables and figures regenerated | PASS | byte-identical CSVs |
| I | Reproduction commands | PASS | REPRODUCIBILITY.md (30) |
| I | Source and evidence packages | PASS | `delivery/` with SHA256SUMS |

## Deliverables

| Item | Status |
|---|---|
| THEORY, ASSUMPTION_LEDGER, THEOREM_REGISTER | done |
| OBJECTIVE_CONTRACT_REPAIR, HISTORICAL_EVIDENCE_RECONCILIATION | done |
| COMPLETE_ENERGETIC_SEPARATOR, INTERVAL_COMPLETENESS_PROOF | done |
| ORIGINAL_WINDOW_STRENGTHENING | done (W4 not implemented) |
| PARAMETRIC_INFORMATION_CAPACITY, PARAMETRIC_CANDIDATE_PROOF, PARAMETRIC_COMPLEXITY | done |
| EXPECTED_DEADLINE_CONFLICTS, EXPECTED_RELAXATION_PROOF | done |
| FLEXIBLE_ORIGINAL_REFERENCE | done |
| CONFLICT_GUIDED_REALIZATION | done (mechanisms B and D NOT DONE) |
| PARAMETER_SYMBOLIC_VERIFICATION, CERTIFICATE_SOUNDNESS | done |
| LITERATURE_MATRIX, DEVELOPMENT_LOG, BENCHMARK_PROTOCOL | done |
| RESEARCH_ANSWERS (107) | done |
| REPRODUCIBILITY, PHASE3_HANDOFF | done |
| Comprehensive report (sections A–U, §168, §169, §185, §187) | done |
| Run manifests, tables (24, covering every §147 item), figures (17, SVG and PNG) | done |
| Figure PDF versions | NOT DONE (SVG and PNG provided) |
| Packaged expected-objective certificate | NOT DONE (Phase 3) |
| Human mathematical review | NOT PERFORMED |
