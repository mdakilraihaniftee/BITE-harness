# Semantic conformance

The matched abstract class uses fixed declared durations, binary guard results,
adopted dependencies, nonpreemptive capacity and the same decision policy as
the host. The inherited finite-support solver also supports a broader
timing-aware private-dependency class. The distinctions constrain every
comparison.

| Dimension | Historical E5 | Formal matched class and production host | Status and consequence |
|---|---|---|---|
| Dependency access | Each speculative alternative gets a branch-local context. Dependents wait for results within that context. | The formal adopted class tests prerequisite completion and activation. Host actions bind only from their actor's authoritative results. | MATCHED for adopted class. UNMATCHED with private exact references and E5. |
| Guard outcomes | Tool success and a branch goal govern promotion among OR alternatives. | Finite guards use actor-authorized OCR text, detections or image presence. Valid probes emit binary observations. Transport failure aborts. | MATCHED for supported successful execution. UNMATCHED with E5 OR semantics. |
| Timing | Operational samples and outcome estimates inform planning. | The runtime narrows support by explicit outcomes. Exact matching uses durations invariant across worlds for each identity. | MATCHED for informational content in the invariant class. UNMATCHED for informative duration models. |
| Completion order | Real asynchronous tasks complete in scheduler order. | In the fixed-duration model, event order is determined by past dispatches and constants. Host batches available callbacks and revalidates if one arrives during planning. | UNMATCHED for physical event equality. Non-informative in the matched model. |
| Eligibility | Authorized tool and branch-local readiness. | Authorized actor-local bindings, active or unresolved feasible guard, unpaid identity and adopted prerequisites. The shield checks batches before scoring. | MATCHED in the declared model. |
| Mandatory priorities | Existing policy and plan-level priorities. | The protected base orders necessary work by bottom level. Exact rollout can choose a different legal batch. Both implementations call the same functions. | MATCHED in the compared arms. |
| Batch admission | Tasks enter the Scheduler and ledger one at a time. | Abstract batches start simultaneously. Host submits one proposal and atomically reserves each operation against current spend. Earlier reservations and unrelated admissions can affect later admission. | UNMATCHED for OS ordering and races. Abstract starts model a controlled no-interference class. |
| Reservations | Scheduler acquires budget before physical start and refunds cancellation while pending. | Snapshot copies paid and pending identities and net spend. The host reserves against current usage. Abstract charges occur at dispatch. | UNMATCHED for intermediate reservation states. Production maintains its own invariant. |
| Physical charge | Dispatch charge becomes irreversible before the backend runs. | The same settlement path applies. Each modeled operation costs a fixed nonnegative vector. Fixtures charge one unit per invocation. | MATCHED for dispatched unit tool calls. UNMATCHED for heterogeneous abstract costs. |
| Cancellation | Unstarted branch work can be cancelled. Started calls drain. | Superseded host operations are withdrawn before dispatch when possible. The formal model has no pre-charge queue. | MATCHED for started work. UNMATCHED for queued cancellations. |
| Resource occupancy | Scheduler tracks physical pool and worker occupancy from reservation until return. | Simulated starts use one pool slot and one worker. Host conservatively projects its own outstanding work. The scheduler rechecks actual capacity. | MATCHED on isolated nominal schedules. UNMATCHED under unrelated work or jitter. |
| Epochs | Existing DAG events can release work. | Root and public completions are decision epochs. Exact wait requires a running operation. Host can discard a proposal after an observation arrives. | MATCHED at idealized epochs. Physical batching can differ. |
| Adoption | Replays selected branch payloads into the active memory. | Finished speculative work stays private until all explicit guards are satisfied. Only the owning actor gets authoritative results. | MATCHED for the adopted class. |
| Artifact dependencies | Speculative chains can bind private artifacts from their same branch. | An unadopted artifact cannot authorize another physical action in the opt-in host contract. | UNMATCHED with E5 and exact Class P. |
| Objective | Seconds to policy completion plus a configured call penalty. | Main abstract objective uses milliseconds and 250 ms per charged unit. Both model and runtime use 15 ms per call in the matched local fixtures. | MATCHED within cohorts. Abstract and fixture populations use different time scales and cost weights. |
| Endpoint | Evidence and drain have separate timing indicators. | The model targets evidence-ready time. The host measures this and waits for physical drain before returning. | MATCHED for evidence-ready comparisons. UNMATCHED when comparing modeled evidence with host return. |

MatchedReference enforces invariant durations for the outcome-matched class.
An induction on dispatches shows that at the same observed history, the IDs
and times of completions are predetermined by prior dispatches and declared
durations. The event order and timestamps cannot distinguish two remaining
worlds. The timing witness has identical early probe outcomes and different
durations. Exact timing-aware results stay separate. Replacing durations by
weighted means changes the workload and supplies a sensitivity experiment.

The historical decomposition keeps both dependency variants timing-aware on
the same world set, durations and objective. Each new dependency comparison
uses the same guard-support rules. Unrestricted clairvoyant choices use a
broader eligibility rule as a lower bound. Root-only is nested under adopted
exact with the same model.

## Source and test locations

- The E5 controller initializes isolated alternative contexts around line 573,
  waits for run.ctx.results around 682, replays selected results around 649,
  and commits completions around 809. Private same-branch image IDs and data
  can authorize descendants before adoption. Obsolete work can be cancelled
  or drained through the existing Scheduler.
- HarnessRuntime supplies prepare, backend, commit and adopt. The
  execute_contingent_plan entry point and validate_plan enforce the existing
  tool and argument contracts.
- The shared decision implementation lives in conditional_rollout.py. Its
  host adapter uses budget and execution snapshots in contingent.py.
- The existing BudgetManager, BudgetAdapter and Scheduler reserve, settle
  and release real units. Revisions are telemetry. A stale proposal is
  revalidated. A safe proposal may still be admitted, and a sibling within
  the same batch may itself increment the revision.
- test_conditional_rollout.py checks exact classes, observational equivalence,
  candidate-set equality, bounds, sampled worker consistency, stale snapshots
  and actor-local adoption. test_contingent.py checks races, refunds and
  irreversible charges separately.

## Negative-14 and private execution

Pools have capacities (1, 1, 2), with three workers. The four operations last
1,575, 1,925, 1,350 and 2,025 ms. Critical-path ordering starts jobs 0, 1 and
3. Job 2 can then complete after one shorter job frees a worker. The archived
objectives are 3,925 and 4,375 ms with four calls each. The current comparison
isolates ordering and rollout. Critical-path ordering alone matches the
exact reference.

Reusing E5 contexts in the host contract would require provenance for a
private prefix across overlapping guard conjunctions and independent actor
duties. Lineage, private binding, invalidation and commit-order rules would
need a separate capability change. The opt-in host therefore retains Class A.
Class P stays an analytical reference.
