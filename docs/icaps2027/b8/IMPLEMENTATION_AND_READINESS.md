# BICAS-VL B8 implementation and readiness

## Source and evidence

The B8 development worktree starts at frozen revision `2379a2dcb46e71eef7a448e8710610c9a5d662c1` on branch `icaps_27-b8`. The original checkout remains at that revision on `icaps_27`. Historical results retain their original names and protocol. The B8 files are pending review in the isolated worktree.

The operator reports that historical TIGRIS campaign `tigris-main-20261210-022956` accounted for 6,715 configurations and passed 284 audit checks, with one warning about A4 trace effects. The campaign directory, the independent review document, and the scientific-review ZIP were unavailable in this session. The operator's counts, the reported 28/32 evidence completions for B3, B6R, and B7, and the diagnosis of four premature purchases remain attributed to the supplied brief. Local PI E0 receipts, development plan generation, existing research implementations, and the frozen source were available for independent checks.

## Implementation

- `commit_late.py` adds the independently verified TIMED policy, a non-speculative waiting check, the existing ample-capacity normal-form oracle, a bounded joint-reference incumbent, verified candidate delay checks, and B6R recovery. It accounts for pathwise future credits separately from charges paid at launch.
- `replay.py` and `live_tools.py` add timer wakeups for opt-in timed methods. The replay clock uses decimal-safe completion dates. The live executor records wall-clock timer lateness, retains protected dates across early results, and turns an empty compatible support into a model-mismatch disposition. Existing B7 keeps its original event contract and configuration fingerprint.
- `timed_reference.py` supplies exact TIMED reference queries when the supported bounded reference finishes. It provides budget-constrained robust makespan, fixed-deadline charge/time optimization, and operating-point dispositions. The existing historical references retain their original objectives.
- `world_complete.py` and `b8_development.py` evaluate every declared world, including per-world paid sets and both modeled and overhead-inclusive deadline status. The B8 mode, robust budget check, and witness status are included in the receipts.
- `duration_profile.py` adds grouped, deployment-scoped empirical intervals and elapsed-conditioned remaining durations. The development study used the frozen nominal E0 profile. The contextual predictor was evaluated separately on held-out E0 calls.
- `confirmation.py` requires checksummed, explicitly scoped historical and development exclusion inventories and selects by stable identity hashes. It also excludes across datasets using hashes of original images. Candidate manifest assembly and a complete historical inventory are external prerequisites.
- TIGRIS accepts any positive independent shard count through the existing launcher, dispatch, and receipt checks. Multi-worker runs still require matching full E0 profiles from distinct compatible nodes. Counts three and five were tested in CPU dispatch logic. GPU capacity and queue eligibility remain allocation-specific.

### Method mapping

Historical B7 and B6R are completion-event controls with their original behavior. The B8 scheduling core is opt-in. B6R-T shares the waiting gate, bounded search budget, timers, verifier, and protected recovery, with structural guidance disabled. B8-LevelB uses precedence-only deduction dates. B8-NoTimer uses the independently verified incumbent before delay edits, and B8-NoWait bypasses the early waiting gate. The inherited physical answer generator and scorer still serve fixed-plan E02L and frozen E01F with explicit methods.

The requested B7-T and B6DR-T controls, natural end-to-end B8 integration, paired shadow attribution at every physical decision, and the B8 full-run statistical and reporting registry remain open. The natural applicability path retains its historical behavior. The source audit identified the natural append-budget check and implicit MODERATE deadline as outstanding corrections. Full B8 experiments should use the new controlled designation before natural results enter the paper.

## Regression evidence

The six selected pytest modules passed all 143 tests in 76.28 seconds on the local CPU. Coverage included the B8 timer, reservation, expiry, support, retry and exact-reference cases; the agentic campaign, live-readiness and refinement suites; and the TIGRIS and SPORC deployment suites. Independent B7 comparison matched the frozen original across all 192 development worlds. New B8 modules and the changed RIT runner passed Ruff. The inherited lint findings in the historical live, policy and runner files remain at the baseline count. The source patch passed `git apply --check` against the original checkout, and the execution guide passed Bash syntax checks.

## Readiness assessment

| Area | Current evidence | Completion gate |
| --- | --- | --- |
| Mathematical validity | Conditional duration-relaxation proof, independent verifier, exact small start-table checks and counterexamples | Human proof review and explicit scope in the paper |
| Scheduler and replay | CPU-tested causal timing, reservations, cancellation, joint verification, fallback, B7 compatibility | Physical timer accuracy and artifact-failure checks |
| Practical scheduling performance | 96-plan development replay and local contextual calibration | Distinguishing structural benefit over B6R-T and replication under measured durations |
| Independent experimental validity | Outcome-blind exclusion and freeze code, proposed controlled design | Complete exclusion inventory, frozen candidate set and finalized endpoints |
| PI | Existing historical deployment and two-stage pipeline | B8 physical development smoke on currently available authorized GPUs |
| TIGRIS | Historical B7 campaign reported complete, odd-count dispatch paths CPU-tested | Reviewed clean B8 revision, revalidated environment, physical smoke, per-worker E0 |
| SPORC | Existing deployment and CPU regression | Native B8 service residency, tool timing and full-context validation |
| Full B8 campaign | Pending | Independent freeze, validated deployment and authorization |

The full B8 campaign has no measured runtime or queue estimate. Small CPU-development timing tells us the verifier overhead per replay. Physical planning requires measured startup, calibrated pilot rates, contention, and actual allocation feasibility. The B8 revision is awaiting publication approval and the physical pilot is awaiting its separate authorization. The new RIT smoke flag is CPU-tested with fixture receipts and includes the timed methods only in the controlled workload.
