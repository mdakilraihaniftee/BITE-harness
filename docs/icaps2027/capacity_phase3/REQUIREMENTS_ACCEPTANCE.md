# Requirements acceptance (Additional Phase 3)

Generated from `REQUIREMENTS_ACCEPTANCE.json` by `scripts/capacity3_manifests.py`. Gate criteria are task Sections 157-169; deliverables Sections 181-218. 'PASS' means the stated criterion was evaluated and met for the stated scope; it does not mean human approval.

| id | requirement | status | evidence |
|---|---|---|---|
| Gate A | Existing correctness repairs (13/3 rejected; 88/21 verified; binding; cross-objective rejection; Reference D local-event; affine/lex; X5 statuses; historical forgery; counts) | PASS | PHASE2_CORRECTNESS_REPAIRS.md; repair_* stages; tests |
| Gate B | Conditioned-separation theory | PASS (scope A1-A5) | CONDITIONED_SEPARATION_PROOF.md; checker |
| Gate C | Additional acquisition forcing | PASS | ACQUISITION_FORCING_PROOF.md; 12 Population C closures |
| Gate D | Joint deadline-charge optimization | PASS (validity; no general exactness claimed) | JOINT_DEADLINE_CHARGE_THEORY.md; EXPECTED_COUPLING_RELAXATION.md |
| Gate E | Independent original reference | PASS (within limits A9) | REFERENCE_EXACTNESS_CONTRACT.md |
| Gate F | Scientific generalization | PASS (completed; hypotheses partly supported) | REPORT sections M-R |
| Gate G | Originality | PARTIAL (targeted search; no human review) | LITERATURE_MATRIX.md |
| Gate H | Reproducibility | PASS (see delivery/ verification) | REPRODUCIBILITY.md; delivery/VERIFICATION |
| S165 | Minimum useful outcome | ACHIEVED | all eight items |
| S166 | Target outcome | LARGELY ACHIEVED (no material historical/external gain; 1 historical interval narrowed by 1%) | REPORT section V |
| S167 | Retrospective target >= 10/29 | ACHIEVED (12 by the new mechanism alone) | GAP_DIAGNOSIS.md |
| S168 | Strong outcome | PARTIAL (no exactness class; no material historical or external gain) | REPORT section V |
| S169 | Hard stopping rule | APPLIED | FINAL_STOP_DECISION.md |
| S181 | Documentation structure | DONE | docs/icaps2027/capacity_phase3/ |
| S182 | Versioned run directory | DONE | this run |
| S183 | Claim manifest | DONE | CLAIMS.json |
| S184 | Delivery archives | DONE after packaging | delivery/ |
| S185 | Permanent regression tests | DONE | tests/parsec_vl/test_capacity_phase3.py |
| S188-201 | Direct research answers | DONE | RESEARCH_ANSWERS.md |
| S203 | Structured summary | DONE | report section 203 |
| S215 | Stop classification | DONE | FINAL_STOP_DECISION.md |
| S217-218 | Phase 4 handoff | DONE | PHASE4_HANDOFF.md |
