# BICAS-VL — Final ICAPS 2027 Results, Discussion, and Supplementary Experimental Results

## 1. Your role

Act as a senior AI research scientist, automated planning and scheduling researcher, experimental scientist, and experienced ICAPS paper author.

Your task is to write the complete **Results and Discussion** section and the complete **Supplementary Experimental Results** section of our final BICAS-VL paper, using the existing mathematical and experimental evidence in the BITE-harness repository.

This is a publication-writing, scientific analysis, visualization, and reproducibility task. It is not a new algorithm-development or experimental-execution task.

The final writing must be suitable for submission to ICAPS 2027.

Do not merely summarize existing reports. Carefully inspect the actual results, understand the methodology, identify the most scientifically meaningful findings, verify the numerical values, and construct a coherent experimental narrative that directly supports the paper's research objectives.

## 2. Project and target files

Project root:

`/home/ai5377/BITE-harness`

Existing Overleaf LaTeX project:

`/home/ai5377/BITE-harness/icaps_27`

Read all existing manuscript sections under:

`/home/ai5377/BITE-harness/icaps_27/Sections`

Pay particular attention to:

- Abstract.
- Introduction.
- Problem statement.
- Methodology.
- Supplementary theoretical justification.
- Existing notation, theorem labels, appendix labels, and cross-references.
- Existing conclusion and any other sections that contain experimental claims.

Do not assume that the previously discussed drafts are identical to the current LaTeX files. Read the actual current files.

Write and complete these two files:

`/home/ai5377/BITE-harness/icaps_27/Sections/result_discussion.tex`

`/home/ai5377/BITE-harness/icaps_27/Sections/supplementary_result.tex`

Generate and store publication figures under:

`/home/ai5377/BITE-harness/icaps_27/Figures`

Inspect the existing LaTeX entry points, document class, bibliography, figure paths, packages, table conventions, and supplementary compilation structure before making changes.

Preserve the official submission template and formatting.

Do not rewrite unrelated sections without authorization. If you discover inconsistencies between the existing manuscript and verified results, record them in a final author-review report and suggest precise corrections.

## 3. Non-negotiable research identity

The paper is:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

B9 is the final internal implementation of BICAS-VL.

The paper concerns an agentic AI scheduling problem, motivated by practical vision-language agents operating with costly external tools, limited acquisition budgets, deadlines, and shared computational resources.

The principal problem is that the necessity of future tool calls may depend on information that the agent has not yet acquired.

Waiting for an observation may avoid unnecessary expenditure but leave insufficient time to complete required acquisitions. Executing speculative acquisitions prematurely may reduce waiting but consume irreversible acquisition budgets.

BICAS-VL addresses this trade-off through three connected components:

1. Information-aware acquisition reasoning, including necessary acquisitions, permissible start times, and minimum sufficient budgets under the appropriate assumptions.
2. Verified conditional scheduling, including resource-aware feasibility and intelligent commitment timing.
3. Information-protected elastic execution, which exploits early tool completions without indiscriminately advancing uncertain acquisitions.

The practical agentic AI system is our PARSEC-VL multi-agent vision-language framework, built upon OpenVLHarness.

Agents remain responsible for reasoning, selecting tools, declaring investigation plans, interpreting acquired evidence, and producing answers. BICAS-VL coordinates the execution of supported conditional plans.

The experimental section must consistently reinforce this research identity.

Do not transform the paper into:

- A general VQA accuracy-improvement paper.
- A new vision-language model paper.
- A claim that multi-agent architectures necessarily outperform single agents.
- A general-purpose agent planning or autonomous reasoning paper.
- A purely engineering-focused tool-parallelization paper.
- An unsupported claim of universal scheduling optimality.

The most important scientific principle is:

**Observe early, commit costly uncertain acquisitions only when necessary, speculate when feasibility requires it, and adapt verified execution to actual tool completions.**

## 4. Strict task boundaries

Do not initiate new research or experiments.

Do not modify BICAS-VL, B9, B8, B7, baselines, verification logic, scoring rules, workloads, populations, protocol freezes, or archived experimental records.

Do not execute GPU experiments, new model inference, new perception inference, new agent trajectories, or new benchmark campaigns.

Do not access TIGRIS or other clusters. All required scientific evidence is already available in the repository and retained archives.

Read-only analysis, CPU recomputation of existing results, statistical reproduction, table generation, figure generation, and LaTeX compilation are permitted.

Do not invent missing results.

Do not regenerate an experimental result to obtain a more favorable outcome.

Do not selectively exclude valid unsuccessful configurations.

Do not change statistical estimands, failure penalties, noninferiority margins, comparison populations, or hypothesis definitions after observing results.

Do not commit, push, submit, or publish anything.

The objective is to maximize scientific clarity, evidence quality, and publication readiness using the existing completed research.

## 5. Authoritative scientific evidence

Begin with the final consolidated archive:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign/archives/BICAS-VL-ICAPS2027-FINAL-COMPACT-SCIENTIFIC-EVIDENCE.zip`

Expected SHA-256:

`41376665a4f7b73fedf3900f76d979c12cefda26ee1662015fa2a16bda10a357`

Expected archive size: 44,144,856 bytes.

Expected archive members: 9,013.

The archive contains the complete consolidated scientific evidence across the final mathematical, modeled, physical, independent, and agentic evaluations.

Inspect the corresponding original result directories where available. Use the archive as an authoritative consolidated index and the original frozen records for detailed analysis.

Read the following archive sections thoroughly:

- `00_READ_FIRST/FINAL_RESEARCH_OVERVIEW.md`
- `00_READ_FIRST/FINAL_CONSOLIDATED_COMPARISON_REPORT.md`
- `00_READ_FIRST/FINAL_RESULTS_INDEX.json`
- `01_RESEARCH_OVERVIEW/`
- `02_MATHEMATICS_AND_PROOFS/`
- `03_HISTORICAL_B7_B8/`
- `04_FINAL_B9_IMPLEMENTATION/`
- `05_MODELED_EXPERIMENTS/`
- `06_NATIVE_QUALIFICATION_AND_MAIN/`
- `07_INDEPENDENT_CONFIRMATION/`
- `08_AUTONOMOUS_AGENT_TRAJECTORIES/`
- `09_AI_GENERATED_PLANS/`
- `10_STATISTICS_AND_AUDITS/`
- `11_FIGURES_AND_TABLES/`
- `12_CLAIMS_AND_LIMITATIONS/`
- `13_REPRODUCIBILITY/`

Especially inspect:

- Authoritative Phase 4 `FINAL_NUMBERS_FREEZE.json`.
- Final mathematical theorem and claim registers.
- Final B9 algorithm and continuation proof.
- Final CPU modeled gate report.
- `B9_STATISTICS_main.json`.
- `B9_STATISTICS_independent.json`.
- `B9_MAIN_AUDIT_final.json`.
- `B9_INDEPENDENT_AUDIT.json`.
- Native H3 trace-based expenditure support records.
- `BICAS_VL_FINAL_AGENTIC_SCIENTIFIC_REPORT.md`.
- `AGENTIC_FINAL_ANALYSIS.json`.
- `AGENTIC_AUDIT.json`.
- Agent-generated plan inventory and physical results.
- Independent exposure ledger and population freeze.
- Negative findings.
- Supported, unsupported, and contradicted claim register.
- Scientific decision and correction ledgers.

The following original directories may also be useful:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign/`

`/home/ai5377/BITE-harness/outputs/b8-final-pi-complete-campaign/`

Locate the authoritative mathematical Phase 4 run and supporting Phase 1–3 evidence through the consolidated research overview.

The final B9 source snapshot is based on:

`ac55de934d034a0e5a0491fc35410fb186875c59`

Do not confuse historical B7 or B8 performance with final BICAS-VL performance.

Several old executive summaries and claim matrices were written before Stages 06 and 07 completed. Their statements that independent confirmation was unavailable are obsolete.

The final consolidated comparison report and completed Stage 06 and Stage 07 records supersede those outdated status statements.

## 6. Scientific evidence verification before writing

Before generating manuscript content:

1. Verify the archive checksum and integrity.
2. Run the existing numerical reproduction script:
   `13_REPRODUCIBILITY/recompute_key_results.py`.
3. Expect all 95 existing numerical checks to pass.
4. Inspect the actual statistical analysis definitions rather than relying exclusively on narrative summaries.
5. Reproduce every main-paper numerical result from its authoritative source.
6. Confirm the denominator and statistical unit of every reported quantity.
7. Check that compared methods share the appropriate investigation, operating point, realized-world protocol, and workload.
8. Verify the exact definitions of acquisition expenditure, unnecessary expenditure, evidence readiness, answer readiness, joint success, and failure-aware latency.
9. Generate a machine-readable claim-to-source mapping for every table, figure, and reported numerical claim.

If earlier conversation summaries or manuscript drafts conflict with the frozen result records, use the frozen records.

Record every discrepancy and correction explicitly.

Never silently choose the more favorable value.

## 7. Main-paper space constraint

This is an ICAPS short paper with four content pages, excluding references.

The Results and Discussion section should occupy approximately 1.5 pages in the existing double-column document, including all text, figures, tables, and captions.

Use approximately three columns as the working space budget.

The preferred design is:

- One compact experimental setup paragraph.
- One principal performance table with development and held-out panels.
- One compact two-panel figure covering deadline stress and execution ablations.
- Four or five tightly connected results paragraphs.
- A short integrated discussion and applicability qualification.

A second small table is allowed only if it genuinely improves comprehension and the final compiled paper remains within the four-page limit.

The approximate three-column allocation is:

- Experimental setup: 0.35 column.
- Main performance and replicated findings: 0.75 column.
- Deadline protection and elastic ablation: 0.85 column.
- Mathematical validation: 0.35 column.
- Practical agentic applicability: 0.45 column.
- Integrated discussion and limitations: 0.25 column.

These are editorial targets, not rigid formatting requirements.

Use the compiled manuscript to make the final allocation.

If necessary, reduce duplicated explanations, shorten captions, and consolidate tables before sacrificing scientifically essential evidence.

Do not violate the official template by shrinking margins, globally reducing font size, changing column dimensions, or using excessively aggressive negative spacing.

## 8. Main-paper experimental narrative

Organize Results and Discussion as a continuous scientific story rather than a sequence of unrelated experiment identifiers.

A suitable structure is:

**Experimental Setup.** Establish what is evaluated, the matched real-tool investigation design, baselines, and principal metrics.

**Acquisition Efficiency and Commitment Timing.** Establish replicated expenditure savings and demonstrate that the information-aware commitment mechanism causes meaningful acquisition differences.

**Deadline Protection and Elastic Execution.** Explain why a cheap ready-action policy is insufficient under restrictive modeled conditions and why the proposed verified execution avoids unnecessary conservative waiting.

**Mathematical Validation and Agentic Applicability.** Connect the mathematical guarantees to validated structural deductions and demonstrate transfer to AI-generated conditional plans.

**Discussion.** Summarize the expenditure–latency–feasibility trade-off, identify the conditions under which the method is useful, and briefly acknowledge material applicability boundaries.

Use concise paragraph headings rather than numerous large subsections if that saves space.

Every results paragraph must contain:

1. The scientific question being investigated.
2. A specific reference to the relevant result.
3. The principal quantitative finding.
4. An explanation of why that finding occurs, supported by the actual mechanism or observations.
5. A connection to the problem statement, methodology, or theoretical justification.

Do not simply write: “Table X shows that our method performs better.”

Explain what the result establishes about information acquisition, conditional commitment, deadline feasibility, or execution efficiency.

## 9. Main-paper experimental setup

Use a compact paragraph establishing the following facts.

The final physical scheduling evaluation includes:

- 64 development investigations.
- 64 held-out investigations selected through documented historical exposure reconciliation.
- Eight visual reasoning benchmarks.
- Four investigation mechanism families.
- Two budget/deadline operating points.
- Six methods in the development campaign.
- Four methods in the held-out campaign.
- 768 development configurations.
- 512 held-out configurations.
- 1,280 total real-tool scheduling configurations across these two separate populations.

The eight datasets are:

- CountQA.
- FSC-147.
- V*Bench.
- FREAK-MCQ.
- SparBench-Tiny.
- ERQA.
- MMSI-Bench.
- MindCube-Tiny.

The main investigation workloads use declared conditional visual tool plans and the actual vision-language tool services.

Explicitly distinguish these externally constructed or controlled investigations from the separate AI-generated plan and autonomous-agent studies.

State the actual backbone, tool services, resource setup, and matching controls after verifying them against the frozen protocol.

Do not use valuable main-paper space to describe every deployment detail.

Define joint scheduling success as:

Evidence completion, deadline compliance, and budget compliance.

Joint scheduling success is not equivalent to correct visual question answering.

Define the primary failure-aware latency loss:

Evidence-ready time for a jointly successful configuration; otherwise the configuration deadline plus 10 seconds.

The acquisition expenditure metric is the committed acquisition-credit total. These credits are modeled logical acquisition costs, not dollar amounts or direct GPU energy measurements.

Provide supplementary cross-references for full experimental settings, metrics, populations, and baseline definitions.

## 10. Main-paper performance table — mandatory

Create one publication-quality table with two panels.

Panel A: Development population, 128 configurations per method.

| Method | Joint success | Total credits | Median failure-aware latency (s) |
|---|---:|---:|---:|
| B3 | 105/128 | 564 | 1.694 |
| B6R | 105/128 | 668 | 1.785 |
| B7 | 106/128 | 668 | 2.016 |
| B8 | 105/128 | 575 | 11.395 |
| B9-EarlyCommit | 106/128 | 646 | 1.905 |
| BICAS-VL | 106/128 | 576 | 2.082 |

Panel B: Held-out population, 128 configurations per method.

| Method | Joint success | Total credits | Median failure-aware latency (s) |
|---|---:|---:|---:|
| B3 | 108/128 | 546 | 1.344 |
| B7 | 108/128 | 646 | 1.579 |
| B9-EarlyCommit | 108/128 | 628 | 1.638 |
| BICAS-VL | 107/128 | 560 | 1.711 |

Recompute these numbers before publication.

Use scientifically descriptive method names rather than unexplained internal B-labels.

Suggested names:

- Ready-action: B3.
- Protected-greedy or another accurately verified descriptor: B6R.
- Dynamic speculation: B7.
- Protected verified execution: B8.
- EarlyCommit: B9-EarlyCommit.
- BICAS-VL: B9.

Inspect the actual baseline implementations before finalizing the names. Preserve a complete mapping in the supplement.

Do not incorrectly bold BICAS-VL as numerically best in columns where it is not best. Highlight our method through its row label or a subtle formatting distinction. If bolding numeric minima or maxima, apply the rule consistently.

Do not omit B3 because it is cheaper or faster in ordinary physical execution. The modeled deadline-protection result explains the additional value of verified scheduling.

Keep the development and held-out populations separate.

Do not calculate a pooled p-value or imply that B8 and B6R were evaluated on the held-out population.

If space requires reducing the main table, B6R may be moved to the full supplementary table, provided the text identifies that the full comparison includes six methods.

The core Ready-action, Dynamic, Protected, EarlyCommit, and BICAS-VL comparisons must remain understandable.

## 11. Main finding: acquisition efficiency and replicated cost–latency trade-off

This should be the strongest primary performance finding.

### H1: Acquisition expenditure against dynamic speculation

Development:

- B7: 668 committed credits.
- BICAS-VL: 576 committed credits.
- Reduction: 92 credits, or 13.77%.
- Investigation-level comparison: 29 cheaper, 1 more expensive, 34 ties.
- Exact two-sided sign-test p-value: approximately 5.77 × 10^-8.

Held-out:

- B7: 646 committed credits.
- BICAS-VL: 560 committed credits.
- Reduction: 86 credits, or 13.31%.
- Investigation-level comparison: 26 cheaper, 2 more expensive, 36 ties.
- Exact two-sided sign-test p-value: approximately 3.03 × 10^-6.

The expenditure savings also hold when restricting the comparison to common successful configurations. Recompute and include that supporting analysis in the supplement.

Observed joint-success counts:

- Development: 106/128 for both BICAS-VL and B7.
- Held-out: 107/128 for BICAS-VL and 108/128 for B7.

Do not claim demonstrated success-rate equivalence or noninferiority unless supported by the specified analysis.

### H2: Practical latency noninferiority against ready-action scheduling

Prespecified margin: 0.5 seconds.

The primary estimand is the median across investigations of the mean paired failure-aware latency difference over the two operating points.

Development:

- Median paired difference: +0.050 seconds.
- One-sided upper confidence bound: +0.091 seconds.
- 53/64 investigations below the margin.
- Exact one-sided sign-test p-value: approximately 5.03 × 10^-8.

Held-out:

- Median paired difference: +0.079 seconds.
- One-sided upper confidence bound: +0.119 seconds.
- 53/64 investigations below the margin.
- Exact one-sided sign-test p-value: approximately 5.03 × 10^-8.

Use the final frozen exact sign noninferiority procedure. Do not substitute an earlier proposed Wilcoxon procedure.

### Required scientific finding

Explain that BICAS-VL reduces expenditure relative to dynamic speculative scheduling while retaining practical latency competitiveness relative to the fast ready-action baseline.

The benefits reproduce on a separate held-out investigation population.

The results establish a useful expenditure–latency–feasibility trade-off, not unconditional superiority over every baseline.

Connect this finding to the budget constraint and conditional acquisition objective in the problem statement.

## 12. Main mechanism finding: delayed commitment

This is a central ablation of the proposed research idea and must appear in the main paper.

The EarlyCommit intervention tests whether prematurely advancing uncertain acquisitions changes actual acquisition expenditure.

Inspect its exact implementation and distinguish intervention-eligible configurations from no-feasible-intervention controls.

Development:

- BICAS-VL wins: 21 investigations.
- EarlyCommit wins: 0.
- Ties: 43.
- Unnecessary acquisition credits avoided: 72.
- Total committed credits avoided: 70.
- Unnecessary credits avoided on common successful configurations: 60.
- Exact two-sided sign-test p-value: approximately 9.54 × 10^-7.

Held-out:

- BICAS-VL wins: 20.
- EarlyCommit wins: 1.
- Ties: 43.
- Unnecessary acquisition credits avoided: 68.
- Total committed credits avoided: 68.
- Unnecessary credits avoided on common successful configurations: 56.
- Exact two-sided sign-test p-value: approximately 2.10 × 10^-5.

The investigation-level H3 comparator first compares joint-success counts across the two operating points. When tied, it compares unnecessary expenditure where both methods succeed.

Do not describe H3 as a simple credit-only test.

Use the authoritative trace-based frozen unnecessary-acquisition definition. Some older raw attribution fields differ from the final metric.

Actual planned intervention counts:

- Development: 64 intervention configurations and 64 no-feasible-intervention controls.
- Held-out: 60 intervention configurations and 68 no-feasible-intervention controls.

Equal realized expenditure is not equivalent to no intervention.

### Required scientific finding

Explain that the matched commitment intervention supports the importance of when a tool acquisition is purchased.

By preserving time for an unresolved observation to arrive, BICAS-VL can avoid paying for acquisitions that later become unnecessary.

Reference the relevant theoretical justification on least acquisitions, information protection, and delayed commitment.

The findings support the central information-aware scheduling mechanism rather than simply demonstrating implementation speed.

Report this main result in a concise paragraph. Place full intervention details, controls, and trace examples in the supplement.

## 13. Main finding: why deadline protection matters

A reviewer may ask why the agent cannot simply use ready-action scheduling, which is often faster and cheaper under ordinary physical conditions.

The modeled duration-stress study answers this question.

Use the final 34,684-world-run CPU gate population, not an earlier implementation-stage run.

For each principal stress condition, the relevant comparison contains 252 modeled world runs per method.

| Stress parameter | B3 successes | B7 successes | B8 successes | BICAS-VL successes |
|---|---:|---:|---:|---:|
| 0.00 | 252 | 252 | 252 | 252 |
| 0.25 | 252 | 252 | 252 | 252 |
| 0.50 | 252 | 252 | 252 | 252 |
| 0.75 | 250 | 252 | 252 | 252 |
| 0.90 | 218 | 231 | 252 | 252 |
| 1.00 | 174 | 205 | 252 | 252 |

Verify the exact duration interpolation formula in the experiment implementation.

At the full conservative envelope:

- Ready-action: 174/252, approximately 69.0%.
- Dynamic speculation: 205/252, approximately 81.3%.
- Protected verified execution: 252/252.
- BICAS-VL: 252/252.

The principal figure must use the unweighted successful-world fraction, not the probability-weighted success field.

All-world robustness also supports the result:

- B3: 62/128 robust plan points.
- B7: 87/128.
- BICAS-VL: 128/128.
- B8: 128/128.

Verify these counts and report full details in the supplement.

At 1.25 times the duration envelope, all principal methods achieve 50/252 joint successes.

Include this boundary condition in the supplementary stress evaluation and acknowledge the model-relative nature of deadline protection.

Native controlled latency injection was not performed. Do not imply otherwise.

### Required scientific finding

Explain that avoiding speculation alone can be insufficient when actions must begin before information becomes available.

Verified conditional scheduling provides modeled deadline protection, while BICAS-VL preserves that protection without retaining unnecessary physical waiting.

The stress comparison supports the acquisition timing, resource-conditioned necessity, and feasibility arguments in the methodology and theoretical justification.

## 14. Main finding: elastic execution

Report the principal physical comparison against protected verified execution.

BICAS-VL and B8 use identical root witnesses on all 128 evaluated main plan points.

The primary descriptive paired latency improvement is:

- Investigation-level median relative reduction: 73.01179%.
- 95% paired bootstrap confidence interval: 68.15%–79.12%.
- 51/64 investigations faster.
- 2/64 slower.
- 11/64 tied.
- B8 total expenditure: 575 credits.
- BICAS-VL total expenditure: 576 credits.
- B8 joint successes: 105/128.
- BICAS-VL joint successes: 106/128.

The exact estimand is the median across investigations of the investigation-level mean relative reduction in failure-aware latency across operating points.

Do not combine the configuration-level median relative reduction of 72.842% with the investigation-level bootstrap interval.

Use 73.0%, with the 68.2%–79.1% interval, consistently.

The separate method medians are:

- B8: 11.395 seconds.
- BICAS-VL: 2.082 seconds.

These separate medians are not the calculation of the 73.0% paired reduction.

### Required scientific finding

Explain that immediate legal evidence adoption and verified schedule compression remove unnecessary conservative waiting.

Because the initial witnesses are identical, the comparison supports attribution to the execution mechanism rather than a different root planning objective.

The nearly unchanged acquisition expenditure demonstrates that latency reduction is not generally obtained by discarding required acquisitions.

However, this is not proof that BICAS-VL can never spend more than B8 in actual execution.

The detailed cases and theoretical distinction belong in the supplement.

Do not claim a 73% reduction in complete autonomous-agent trajectory latency.

## 15. Main component ablation

Use the final modeled nominal-duration results:

| Variant | Mean evidence-ready latency (s) |
|---|---:|
| B8 protected execution | 11.443 |
| B9-ReleaseOnly | 8.452 |
| B9-AdvanceOnly | 2.189 |
| B9-TranslateOnly | 1.978 |
| Full BICAS-VL | 1.935 |

Each row contains 252 nominal modeled world runs.

All these listed variants achieve joint success on all 252 nominal world runs.

Their mean nominal acquisition expenditure is approximately 5.135 credits per world run.

Verify the precise values and common conditions.

Include a compact ablation figure or a miniature table, preferably as the second panel of the main figure.

### Required scientific finding

Explain the distinct roles of the components:

- Immediate evidence release removes artificial withholding.
- Mandatory-action advancement exploits available slack.
- Verified suffix translation removes avoidable waiting across remaining actions.
- Information protection preserves opportunities to avoid premature uncertain commitments.

Observe that suffix translation accounts for most of the nominal modeled latency benefit, while the full method gives the lowest mean among the listed variants.

Do not claim that every individual component improves every configuration.

Report the complete paired variant comparisons in the supplement, including the six modeled comparisons in which the full method spends more than AdvanceOnly.

## 16. Main mathematical validation

The methodology includes mathematical acquisition characterizations and capacity-conditioned deductions. The experimental section must briefly establish that these results have computational support.

Use the authoritative Phase 4 evidence:

- 318 exact-reference records.
- 313 distinct numeric configurations.
- 183 labeled structural signatures.
- 636 strict-below SMT queries returning UNSAT.
- 479 validated cuts.
- 1,157 verified principal certificates.
- 106 previously positive expected-objective gaps.
- Combined X11 closes 74 of these gaps.
- Combined X11 closes or materially reduces 88 of 106.

If space permits, report the isolated and combined bound comparisons:

| Bound | Fully closed gaps | Closed or materially reduced |
|---|---:|---:|
| X7 | 24 | 29 |
| X9 | 50 | 68 |
| X11 | 74 | 88 |

Interpret X7, X9, and X11 using their actual definitions.

Do not attribute all 88 improvements exclusively to our structural acquisition deductions. The combined bound includes generic scenario-grouping contributions.

The supplementary section should clearly distinguish the specific structural deductions from the combined optimization improvement.

Do not claim general finite-capacity exactness, universal solver acceleration, or superior bounds on PSPLIB.

Use a concise main-paper paragraph rather than an extensive mathematical result table.

### Required scientific finding

Explain that the theoretical deductions provide useful, checkable constraints on when acquisitions become necessary and what expenditure can be avoided or forced.

The mathematical experiments validate the computational construction and strength of these deductions.

They complement the physical scheduling evidence but do not prove that structural guidance is solely responsible for the physical improvements.

Numerical checks do not replace theorem proofs.

## 17. Main practical agentic applicability finding

This paragraph is essential for maintaining the paper's agentic AI identity.

The final work contains two practical agentic studies.

### Experiment B: AI-generated conditional plans

This is the strongest direct mechanism evidence involving agent-generated plans.

- 64 plan-generation attempts.
- 13 eligible conditional investigations.
- Two operating points.
- Five scheduling methods.
- 130 matched physical executions.
- Every method achieves 24/26 joint successes.
- BICAS-VL expenditure: 30 credits.
- EarlyCommit expenditure: 36 credits.
- Six unused speculative credits avoided by BICAS-VL.
- One completed affected plan exhibits approximately 85%–86% earlier evidence readiness relative to protected execution across both operating points.

Verify the underlying traces.

Do not report the individual-plan improvement as an aggregate experiment-wide improvement.

Ten of the 13 eligible plans are no-improvement controls. Only three provide meaningful acquisition-scheduling opportunities.

The results are therefore descriptive evidence of mechanism transfer, not a broad statistically established autonomous-agent performance advantage.

### Experiment A: Complete autonomous trajectories

The full agent evaluation contains:

- 64 questions.
- Six system or scheduling arms.
- 384 complete trajectories.
- Actual model reasoning, worker communication, visual tools, and final answers.
- Zero recorded budget violations.
- One actual BICAS-VL activation in its 64-trajectory arm.
- Three accepted elastic timing edits during that episode.

The single activated plan was nonconditional.

No significant end-to-end improvement against the other multi-agent arms was established.

The main paper should briefly communicate successful system integration and the limited availability of suitable conditional plans.

Include the 1/64 natural activation rate and the 13/64 generated-plan eligibility rate, either in this paragraph or a concise limitation sentence.

Do not devote a full main-paper table to autonomous VQA accuracy. The complete results belong in the supplement.

### Required scientific finding

Explain that BICAS-VL is an operational scheduling component for practical vision-language agent workflows when the agents expose appropriate conditional investigations.

The generated-plan results directly demonstrate the acquisition mechanism in agent-generated work, while the unrestricted trajectories identify plan availability as an applicability condition.

This preserves the original agentic AI motivation without implying unsupported full-system improvement.

## 18. Main-paper generic optimizer qualification

The final BICAS-VL runtime is behaviorally identical to VTO-Elastic across:

- 1,892/1,892 applicable final modeled comparisons.
- 2,704/2,704 generated-plan replay comparisons.

Report this succinctly in the main discussion or mathematical validation paragraph, with the detailed comparison in the supplement.

Do not claim that BICAS-VL's structural guidance yields empirically distinct runtime behavior or superior scheduling performance relative to VTO-Elastic.

The paper's contribution consists of the acquisition characterizations, resource-conditioned reasoning, and verified information-protected execution principles.

This is a different claim from demonstrating a unique search algorithm that outperforms generic optimization.

## 19. Main-paper figure generation

Generate one compact two-panel figure:

**Panel (a): Modeled deadline protection.**

Use the full six-level stress series.

Plot Ready-action, Dynamic speculation, and BICAS-VL.

Protected execution must be identified as sharing the BICAS-VL modeled curve when relevant. Other coincident baseline curves may be explained in the caption and shown completely in the supplement.

The horizontal axis should use the actual duration stress parameter. Do not label it as a simple percentage of total runtime if the implementation interpolates between nominal and conservative durations.

The vertical axis should show unweighted joint scheduling success.

**Panel (b): Elastic execution ablation.**

Show protected execution, immediate release, mandatory advancement, suffix translation, and full BICAS-VL using the verified nominal modeled means.

Clearly label the panel as modeled.

Use the actual physical 73.0% paired latency improvement in the nearby text rather than visually conflating modeled and measured physical quantities.

Suggested filename:

`Figures/bicas_main_stress_elastic.pdf`

Generate the figure using reproducible scripts and frozen numeric source data.

If the two-panel figure is too small to read in one column, adjust the layout or use a vertically stacked composition.

Do not create oversized decorative figures.

The scientific content must remain legible at its final printed dimensions.

## 20. Main-paper discussion

The final discussion should answer the following questions concisely:

Why does the acquisition mechanism matter?

Because future tool necessity depends on information not yet acquired, and premature irreversible commitment may waste acquisition budget.

Why is waiting alone insufficient?

Because resource contention and restrictive deadlines can force early acquisition before the relevant observations become available.

Why is elastic execution important?

Because conservative duration assumptions otherwise introduce unnecessary waiting during ordinary tool execution.

What is the practical achievement?

Replicated expenditure savings, prespecified latency competitiveness, modeled deadline protection, and substantial latency improvement relative to protected execution.

What is the applicability boundary?

The method operates on supported declared conditional investigations. Complete autonomous benefits depend on agents exposing suitable plans.

What is the guarantee boundary?

Verified feasibility is model-relative and depends on duration, outcome, dispatch, and verification assumptions. Duration overruns and unsupported observations invoke protected recovery.

Do not make the discussion a long negative-results narrative.

Keep it focused on interpreting the central positive findings, while preserving the qualifications necessary for a scientifically correct conclusion.

## 21. Complete supplementary experimental section

Write a comprehensive supplementary experimental section in `supplementary_result.tex`.

The supplement should contain all relevant final experiments, detailed controls, statistical procedures, supporting findings, and evidence needed to address likely reviewer questions.

Avoid redundant theorem proofs: the existing theoretical justification should provide those.

The supplementary results should explain how the theoretical properties and implemented mechanisms were evaluated.

Use stable, unique LaTeX labels and meaningful subsection names.

The following subsections are mandatory unless an item is demonstrably unavailable, redundant, invalid, or outside the paper's scope. Document any omission.

### S1. Detailed experimental setup

Include:

- Research questions and claim-to-experiment mapping.
- Backbone and model configuration.
- Visual tool services and tool functionality.
- Hardware and execution environment.
- Eight datasets, question populations, and workload distributions.
- Four mechanism families and representative investigation structures.
- Plan schemas, observation guards, precedence, resources, acquisition costs, and possible worlds.
- Both operating-point definitions.
- Deadline and budget derivation.
- Duration calibration and conservative envelope construction.
- Comparison fairness and matching.
- Method definitions and internal identifier mapping.
- Joint success, expenditure, unnecessary expenditure, evidence-ready latency, answer-ready latency, failure-aware loss, and answer scoring.
- Distinction between controlled investigations, generated plans, and unrestricted trajectories.
- Statistical units and exclusions.
- Frozen evaluation protocol and evaluation order.

Clarify exactly which aspects are shared across methods and which are changed by each scheduler.

### S2. Mathematical validation and optimization effectiveness

Include the authoritative Phase 4 experimental results.

Required coverage:

- 318 exact-reference records, 313 distinct numeric configurations, and 183 labeled structural signatures.
- Expected and robust exact-reference comparisons.
- 636 strict-below SMT UNSAT checks.
- 479 validated cuts.
- 1,157 verified principal certificates.
- 727 additional retained scalability certificates, where the authoritative definitions support this label.
- Complete X7, X9, X10, X11 and relevant structural baseline comparisons.
- Expected-objective and robust-objective gap closure.
- Results by instance size and structural family.
- Sampled versus deliberately structured populations.
- Scalar-reference and flexible-reference validation.
- Certificate corruption and mutation testing.
- Symbolic property testing, including vacuous cases.
- Necessary-presence, timing-bound, deadline-charge, and certificate-conversion controls.
- Resource-conditioned acquisition witnesses.
- Relevant numerical and semantic regression tests.
- Scaling layouts, certificate sizes, construction time, and verification time.
- Historical positive-width intervals and PSPLIB comparisons.

Include the meaningful negative controls:

- Combined X11 benefits partly depend on generic scenario grouping.
- LE exceeds generic X10 on 20/165 models, while X10 exceeds LE on 30/165.
- No improvement over the strongest retained PSPLIB bound on 96 records.
- No full closure of the 57 retained historical positive-width intervals.
- Larger certificate experiments do not establish scalable exact optimization.

Verify every number from the final authoritative mathematical freeze.

Use the Phase 4 authoritative corrected results, rather than treating Phase 3 and Phase 4 reruns as independent additional samples.

Explain how the evidence supports the corresponding theoretical justification.

### S3. Complete modeled scheduling experiments

Use the final 34,684-world-run modeled evaluation.

Report the complete method-by-condition results, including:

- Nominal durations.
- All intermediate stress levels.
- Full conservative durations.
- Mixed durations.
- Historical duration replay.
- One-action 1.5-times-envelope overruns.
- All-action 1.25-times-envelope overruns.
- Applicable boundary or one-millisecond edge tests.
- All-world robust feasibility.
- Expected and unweighted joint success.
- Mean and median evidence-ready times.
- Acquisition expenditure.
- Unnecessary expenditure.
- Budget compliance.
- Verification and execution failure counts.

Include the modeled BICAS-VL/B8 matched comparison:

- 4,288 paired world runs.
- 1,234 identical outcomes.
- Zero BICAS-VL higher-expenditure cases in this particular modeled comparison.
- Zero later-completion cases.
- Zero lost-success cases.
- 164 gained-success cases.

Report this as a finite evaluation, not a theorem of universal physical dominance.

For individual action overruns, verify and include the recorded 1,318/1,374 versus 1,154/1,374 successes for BICAS-VL and B8.

Report the beyond-envelope boundary instead of truncating the stress graph at the favorable 100% point.

The earlier modeled implementation-stage run may be documented for provenance but should not be pooled with the final modeled results.

### S4. Full ablation studies

Include:

- Protected execution versus full BICAS-VL.
- ReleaseOnly.
- AdvanceOnly.
- TranslateOnly.
- EarlyCommit.
- VTO.
- VTO-Elastic.
- Identical root witness analysis.
- Accepted transformation and cancellation behavior.
- Timing protection and guard availability.
- Matched modeled component comparisons.
- Physical commitment-timing intervention.
- No-feasible-intervention controls.
- Representative trace timelines showing actual differences.

Report full nominal and stressed variant results.

For EarlyCommit, provide:

- The exact intervention construction.
- Eligibility criteria.
- Successful intervention counts.
- No-intervention controls.
- Actual commitment timing differences.
- Trace-based unnecessary expenditure.
- All paired wins, losses, and ties.
- Common-success comparisons.
- The independent loss decided by joint success.

Include VTO-Elastic identity on all tested applicable pairs.

Do not present generic optimizer identity as evidence of distinctive structural superiority.

### S5. Live-shadow and native qualification

Report the 192 live-shadow validation records and the 96 native qualification configurations.

Include:

- Qualification selection procedure.
- Every qualification gate.
- Per-method endpoint results.
- Equal qualification B8 and BICAS-VL expenditure.
- Equal qualification joint-success counts.
- The 16/16 faster matched BICAS-VL/B8 configurations.
- The approximately 79.4% qualification paired latency reduction.
- Verification overhead.
- Budget and resource integrity.
- Qualification decision.

Describe qualification and live-shadow evidence as developmental operational validation rather than independent confirmatory evidence.

Do not pool their results into the final primary statistical tests.

### S6. Complete main physical campaign

Provide the full 768-configuration development-population evaluation.

Include:

- All six methods.
- All eight datasets.
- All four mechanism families.
- Both operating points.
- Per-dataset and per-family results.
- Per-operating-point results.
- Evidence completion.
- Joint success.
- Deadline compliance.
- Total and unnecessary acquisition expenditure.
- Failure-aware latency.
- Successful evidence-ready latency.
- Answer-ready latency.
- Answer correctness and scoring coverage.
- Paired comparison distributions.
- Common-success analysis.
- Actual scheduler activation and transformation counts.
- Physical execution exceptions.
- Per-wave results and timing stability.

In particular, include the complete BICAS-VL/B8 dataset-level latency reductions:

- CountQA: approximately 58.5%.
- FSC-147: approximately 90.2%.
- V*Bench: approximately 64.9%.
- FREAK-MCQ: 0%.
- SparBench-Tiny: approximately 82.4%.
- ERQA: approximately 72.4%.
- MMSI-Bench: approximately 80.2%.
- MindCube-Tiny: approximately 85.3%.

Verify the exact paired aggregation underlying these values.

The seven positive benchmark-family medians provide useful evidence that the elastic execution effect is not confined to one dataset.

Include FREAK-MCQ and explain the observed tool and partial-evidence behavior. Do not delete it.

### S7. Complete independent confirmation

This is essential.

Document the exposure reconciliation and selection procedure, including:

- Candidate corpus of 7,439 questions.
- Historical exposure ledger.
- 1,404 archived exposure records.
- 985 unique exposed questions.
- 1,891 candidates excluded for documented overlap.
- Zero unresolved references in the final reconciliation.
- Question-identity, content-hash, and image-hash exclusions.
- Selection seeds.
- Frozen population.
- Dataset and mechanism-family balance.
- Disjointness from the main and autonomous-agent populations.
- Remaining assumptions concerning undocumented historical exposure.

Describe the population as held out relative to the documented development-exposure reconciliation. Do not claim absence of pretraining exposure.

Report all 512 physical configurations and all four methods.

Include the complete H1–H3 replication.

Provide a per-dataset expenditure analysis.

The previously verified independent BICAS-VL savings relative to B7 are:

- FSC-147: 20 credits.
- FREAK-MCQ: 18 credits.
- CountQA: 16 credits.
- ERQA: 10 credits.
- SparBench-Tiny: 10 credits.
- V*Bench: 6 credits.
- MindCube-Tiny: 4 credits.
- MMSI-Bench: 2 credits.

These sum to 86 credits.

Reproduce the values before use.

This is particularly valuable cross-benchmark evidence because every held-out dataset exhibits lower total acquisition expenditure against B7.

Report corresponding success and latency outcomes alongside it.

Do not interpret eight dataset-specific descriptive comparisons as eight independently significant hypothesis tests.

### S8. Statistical methodology and robustness

Include the complete fixed-sequence H1–H3 evaluation protocol.

Document:

- Investigation-level pairing.
- Aggregation across the two operating points.
- Exact sign tests.
- Direction of each hypothesis.
- Tie handling.
- Noninferiority margin and one-sided confidence bound.
- Actual frozen statistical method.
- Bootstrap sampling unit, replicates, seeds, and confidence levels.
- Effect sizes.
- Common-success comparisons.
- Multiple-comparison correction for secondary or agentic analyses where applicable.
- Distinction between prespecified primary and descriptive secondary results.
- Development-population exposure status.

Report failure-penalty sensitivity at 0, 5, 10, and 20 seconds.

Verify that the main and independent H2 median results remain approximately 0.050 and 0.079 seconds under the recorded sensitivity conditions.

Report the associated upper bounds and decisions.

Include expenditure effect sizes and bootstrap intervals.

Include the exact definition and aggregation of the BICAS-VL/B8 73.0% relative reduction.

Use investigation-level resampling for corresponding clustered estimates.

Do not treat all configurations, scenario executions, or repeated operating points as independent observations.

Do not report rounded p-values of zero. Recover or appropriately bound the underlying value.

### S9. Runtime verification, overhead, and execution integrity

Include:

- Candidate generation and verification overhead.
- Verification latency distributions and sample counts.
- Scheduler computation time.
- Accepted suffix translations.
- Accepted mandatory-action advancements.
- Rejected candidates.
- Re-certification.
- Absorbed timing deviations.
- Actual dispatch delay.
- Stale candidate rejection.
- Budget accounting.
- Resource occupancy.
- Guard correctness.
- Nonanticipativity.
- Immutable execution history.
- Required evidence completion.
- Duration overruns and protected fallback.

Representative final verification p99 values:

- Modeled CPU: approximately 0.871 ms.
- Native qualification: approximately 1.81 ms.
- Native main worst wave: approximately 2.323 ms.
- Independent confirmation: approximately 1.897 ms.
- Live shadow: approximately 2.6 ms.

Verify the exact populations and measurement definitions.

Native offline re-certification counts:

- Qualification: 150.
- Main: 1,184.
- Independent: 1,090.
- Total: 2,424.

The recorded integrity audits report zero integrity violations under their implemented checks.

Do not describe the auditor as a completely independent solver if it shares verifier primitives.

Include the actual timing-edit activity:

- Main: 105/128 configurations with accepted timing edits; 189 suffix translations and seven mandatory-action advancements.
- Independent: 93/128 configurations with accepted timing edits; 161 suffix translations and four advancements.

Verify all counters.

Differentiate physical overrun configurations, explicit transition events, and final witness invalidation classifications.

Do not combine these distinct counts.

The modeled nonanticipativity report contains a denominator inconsistency: 16,732 PASS plus 1,536 NOT_APPLICABLE differs from the reported 18,084 world pairs.

Reconcile the actual record-level counts and units before quoting a denominator.

If the discrepancy cannot be resolved from the source, disclose it and avoid presenting an unsupported total.

### S10. Complete AI-generated conditional plan evaluation

Include all 64 plan-generation attempts.

Report the complete disposition counts:

- Eligible: 13.
- Not conditional: 38.
- Not physically executable: 5.
- Too few actions: 3.
- Invalid: 3.
- Malformed: 2.

Include eligibility by dataset and mechanism family.

Include all five physical scheduling methods and all 130 configurations.

Expected aggregate values:

| Method | Joint success | Credits | Median evidence-ready latency (s) |
|---|---:|---:|---:|
| B3 | 24/26 | 30 | 1.2553 |
| B7 | 24/26 | 30 | 1.2772 |
| B8 | 24/26 | 30 | 1.6307 |
| BICAS-VL | 24/26 | 30 | 1.4176 |
| EarlyCommit | 24/26 | 36 | 1.2970 |

Verify all values.

Include the six avoided speculative credits, protected evidence holds, and representative completed-plan timing improvements.

Create an actual trace-derived timeline for the completed model-generated MMSI-Bench investigation that benefits from elastic execution, showing both operating points or one clearly identified representative operating point.

Include the three generated plans where acquisition-timing differences are meaningful.

Use actual event timestamps, tool calls, observed outcomes, charges, and cancellation events.

Include the ten no-improvement controls and all ten partial outcomes, which arise from the common VStarBench perception failure.

Include the 2,704 VTO-Elastic identity comparisons:

- 52 nominal.
- 52 conservative.
- 2,600 perturbed.

Do not claim broad significance or aggregate latency superiority where it was not established.

### S11. Complete autonomous agent evaluation

Include all 384 complete trajectories.

Describe the original agent harness, reasoning loop, coordinator and worker roles, communication, shared budget, tool-call interface, and scheduling integration.

Report the complete six-arm comparison:

| Method | Correct/64 | Correct within limits/64 | Median latency (s) | Mean tool calls |
|---|---:|---:|---:|---:|
| B1 | 33 | 33 | 11.1595 | 1.4062 |
| B3 | 33 | 29 | 34.3239 | 7.5625 |
| B7 | 31 | 27 | 35.5877 | 7.7656 |
| B8 | 36 | 34 | 35.8140 | 7.1562 |
| BICAS-VL | 35 | 31 | 36.6331 | 8.1719 |
| EarlyCommit | 30 | 28 | 34.0028 | 7.0938 |

Include:

- Accuracy confidence intervals.
- Correct-within-limits results.
- Full trajectory latency.
- Model requests.
- Tool calls.
- Tokens and communication overhead where recorded.
- Deadline failures.
- Budget compliance.
- Matched statistical comparisons.
- Multiple-comparison correction.
- Applicability and activation rates.
- Plan-tool request and rejection funnel.
- Ledger-denied tool requests.
- End-to-end answer scoring.

Document that 88 worker-ledger-denied requests were refused rather than physically executed, and were not charged.

Do not confuse requested, permitted, dispatched, completed, and charged actions.

Include the representative archived trajectory narratives.

Use the successful BICAS-VL activation as an integration demonstration, not as proof of autonomous conditional commitment improvement.

Its four grounding actions were nonconditional.

Explain that only 1/64 BICAS-VL trajectories activated the frozen scheduler and that the unrestricted experiment did not establish an end-to-end improvement.

The B1 system-level comparison is a comparison of architectures as well as scheduling, and must be identified accordingly.

Do not use the absence of statistically significant differences as evidence of equivalence or noninferiority.

### S12. Relevant historical supporting experiments

Include earlier evidence only when it strengthens understanding of the final method.

Useful historical material includes:

- Earlier exact acquisition characterization studies.
- Historical modeled scheduling results.
- Observable-history and nonanticipativity validation.
- Earlier B8 physical execution.
- Historical commitment-timing ablation.
- Duration calibration and envelope exceedance.
- Protected waiting diagnosis motivating B9.
- Historical G02 repetitions.
- Historical G03 serialization and resource-contention diagnostics.
- Historical G04 ablations.
- Scoring corrections and reproducibility controls.

Clearly identify the historical method and development status.

Do not combine B7 or B8 results with final BICAS-VL primary results.

The compact archive contains historical G02–G04 completion receipts and merged summaries for eight batches totaling 480 configurations. Some batches completed operationally but failed their pilot gates.

Inspect the actual statuses.

Do not describe these as 480 successful confirmatory experiments.

If detailed raw records are missing, preserve the limitation rather than inventing granular results.

Early smoke tests, deployment recovery logs, failed infrastructure attempts, and superseded experiments need not occupy lengthy publication sections unless relevant to a reported scientific conclusion.

### S13. Limitations, robustness boundaries, and reproducibility

Include a concise but complete account of:

- Declared conditional plan requirements.
- Rare natural scheduler activation.
- No established autonomous end-to-end superiority.
- VTO-Elastic behavioral identity.
- Model-relative deadline guarantees.
- Duration calibration and physical exceedances.
- Recovery and unsupported observations.
- Finite-capacity necessary conditions rather than universal exactness.
- Bounded root-policy search rather than universal optimality.
- Shared verifier/auditor implementation limitations.
- Single-backbone and deployment scope.
- Historical development exposure.
- Mathematical proof review status.
- Corrected scoring and reporting definitions.
- Reproduction instructions and source provenance.

Include the complete relevant negative findings in appropriately scoped discussions and tables.

Do not conceal material unfavorable evidence. The correct editorial strategy is to prioritize scientifically meaningful positive findings in the main paper while preserving complete supporting comparisons and applicability boundaries in the supplement.

## 22. Supplementary figures

Generate publication-quality figures where they materially improve understanding.

Prioritize the following:

1. Mathematical gap closure by bound and instance family.
2. Mathematical certificate construction and verification scaling.
3. Complete modeled duration-stress curves, including beyond-envelope conditions.
4. Modeled expenditure–latency trade-off.
5. Complete elastic component ablation.
6. Native qualification paired latency improvement.
7. Main and held-out performance comparison.
8. Per-dataset BICAS-VL/B8 latency reduction.
9. Per-dataset held-out acquisition savings against B7.
10. Main and held-out EarlyCommit wins/losses/ties.
11. Paired H2 noninferiority results against the 0.5-second margin.
12. Failure-penalty sensitivity.
13. Verification overhead distributions.
14. Accepted timing transformations and recovery breakdown.
15. AI-generated plan eligibility.
16. Actual agent-generated plan scheduling timelines.
17. Autonomous scheduler activation funnel.
18. Complete autonomous agent performance.
19. Representative successful integration episode.
20. Additional scientifically useful case studies where supported by actual records.

Do not automatically generate all 20 figures if some duplicate the information in an existing table.

Consolidate related results into coherent multi-panel figures.

Avoid visual overload.

Each figure must answer a specific research question and have a clear interpretation paragraph.

All new figures should be generated from source data, not manually transcribed graphical estimates.

## 23. Figure design and publication quality

Use reproducible plotting scripts.

Prefer vector PDF for publication figures. Generate high-resolution PNG only where raster imagery is necessary.

Use:

- Consistent font family and text size.
- Legible axis labels and units.
- Consistent scientific method names.
- Colorblind-accessible palettes.
- Consistent color assignment for BICAS-VL and controls.
- Distinguishable line styles and markers.
- Restrained gridlines.
- Accurate axis ranges.
- Clearly labeled confidence intervals.
- Compact legends.
- Minimal white space.
- Meaningful panel labels.
- Appropriate decimal precision.

Make BICAS-VL visually easy to identify without misleading emphasis.

Use zero baselines for bar charts unless there is a clear and disclosed scientific reason not to.

Do not manipulate axis ranges to exaggerate improvements.

Distinguish modeled results, real-tool scheduling results, and complete autonomous trajectory results.

Do not combine those populations within the same plotted statistic.

For timing timelines, show actual timestamps and events.

If a schematic or explanatory diagram is used, identify it as such rather than implying that it is measured experimental data.

Store all publication figures under the existing `Figures` directory and reference them correctly from the LaTeX sources.

Store plotting scripts and source-data mappings in a clearly organized reproducibility location approved by the repository conventions.

## 24. Table generation requirements

Use existing source tables where trustworthy, but regenerate publication tables from the authoritative numeric records when possible.

Prefer compact LaTeX tables using the existing document's supported packages and conventions.

Use meaningful labels and captions.

Every table caption should communicate:

- The population.
- The experimental condition.
- The unit or denominator.
- The metric definition where necessary.
- Whether the results are modeled or physical.
- Whether the analysis is primary or descriptive when relevant.

Avoid enormous tables in the main paper.

Place full per-investigation results in machine-readable evidence rather than printing hundreds of configurations in the supplementary PDF.

Use complete supplementary summary tables, per-dataset tables, distributions, and representative traces.

Report p-values and confidence intervals consistently.

Distinguish:

- Mean from median.
- Paired relative reduction from the ratio of method medians.
- Configuration-level metrics from investigation-level estimands.
- Unweighted success from probability-weighted success.
- Evidence-ready from answer-ready and trajectory latency.
- Total committed expenditure from unnecessary expenditure.
- Scheduling success from answer correctness.
- Successful execution from successful integrity auditing.

## 25. Writing style

Write every manuscript section directly in LaTeX.

Use simple, standard, precise academic English.

The writing must be specific to BICAS-VL and the actual experiments.

Avoid generic AI research language, promotional statements, and vague conclusions.

Do not repeatedly use phrases such as:

- “Our method significantly outperforms existing methods.”
- “The results clearly demonstrate superior performance.”
- “This highlights the effectiveness and robustness of our framework.”

Instead, identify the precise result, comparator, mechanism, and scope.

Every result should lead naturally into its interpretation.

For example, the discussion of expenditure savings should explain why postponed acquisitions can become unnecessary after an observation.

The deadline-stress findings should follow by explaining why waiting is not universally feasible.

The elastic execution results should then establish how verified scheduling can remain practically efficient.

The agent-generated study should close the loop by showing that the mechanism operates on investigations produced by an actual vision-language agent.

Do not repeat the complete methodology in Results and Discussion.

Use existing method terminology and reference the corresponding equations, propositions, theorems, and supplementary sections.

Do not repeat extensive proofs in supplementary results.

The theoretical justification explains why the conditions and deductions are valid.

The experimental supplement explains how those properties were evaluated and what outcomes were observed.

## 26. Scientific claim restrictions

The following claims are not supported and must not appear:

- BICAS-VL achieves state-of-the-art VQA accuracy.
- BICAS-VL improves complete autonomous-agent performance.
- BICAS-VL is universally faster than all baselines.
- BICAS-VL always uses fewer acquisition credits.
- BICAS-VL provides unconditional physical deadline guarantees.
- BICAS-VL achieves universal scheduling optimality.
- The specific structural guidance empirically outperforms VTO-Elastic.
- All combined mathematical gap improvements arise exclusively from new structural deductions.
- Native controlled duration injection was completed.
- All mathematical proofs have been independently human-reviewed.

Use precise comparative statements.

An observed comparable success count is not established statistical equivalence.

Modeled guarantees are not unconditional physical guarantees.

Successful integration is not the same as an end-to-end performance improvement.

Keep these distinctions consistent throughout the main paper, supplement, figure captions, and tables.

## 27. Numerical and scientific consistency checks

Before finalizing, explicitly audit the following known issues.

1. Use 73.0% investigation-level paired relative latency reduction with the matching 68.2%–79.1% interval. Do not pair the configuration-level 72.8% reduction with that interval.

2. The main physical population is a development population, not an independently held-out population.

3. The held-out campaign contains four methods, not six.

4. H2 uses the final exact sign noninferiority procedure and 0.5-second margin.

5. H3 compares joint-success counts first, then unnecessary expenditure on common successes.

6. H3 unnecessary expenditure must follow the frozen trace-based definition.

7. No-intervention controls and equal-expenditure outcomes are different.

8. Explicit overrun events, physical duration exceedances, and final witness classifications are different counts.

9. Verify the modeled nonanticipativity denominator discrepancy.

10. The final modeled nominal BICAS-VL mean evidence-ready latency is 1.935 seconds. Do not substitute the earlier prototype value of approximately 1.900 seconds.

11. The 88/106 combined bound improvement includes generic scenario grouping.

12. Phase 4 reruns and Phase 3 predecessor records are not independent datasets.

13. Experiment B contains 13 eligible plans, not 64 successfully executed conditional plans.

14. Experiment A and Experiment B use the same 64-question agentic population. Do not describe them as mutually independent populations.

15. The sole autonomous BICAS-VL activation is nonconditional.

16. Experiment B's approximately 85%–86% latency improvement concerns one completed affected plan, not the overall population.

17. BICAS-VL and VTO-Elastic behavior agrees on tested pairs; finite agreement does not prove universal equivalence.

18. Physical integrity audits passing does not imply all scientific configurations succeeded.

19. Historical FREAK-MCQ scoring corrections must be respected.

20. Mathematical proof-review status remains pending unless there is explicit evidence of completed author review.

If a discrepancy affects an existing abstract, introduction, problem statement, methodology, or theoretical claim, list the precise location and proposed correction in the author-review report.

Do not silently rewrite those sections.

## 28. Supplementary cross-references

Inspect the actual theorem and appendix labels in the existing manuscript.

Create meaningful references from the main Results and Discussion section to the detailed supplementary evidence.

Examples of appropriate semantic labels are:

- `app:experimental_setup`
- `app:mathematical_validation`
- `app:modeled_stress`
- `app:ablation_results`
- `app:native_qualification`
- `app:main_physical_results`
- `app:independent_confirmation`
- `app:statistical_robustness`
- `app:runtime_verification`
- `app:generated_plans`
- `app:autonomous_agents`
- `app:historical_results`
- `app:experimental_limitations`

Use or adapt the actual document's label conventions.

Ensure that the main-paper references point to real supplementary sections.

If the main paper and supplement are compiled independently, use a reliable cross-document referencing method supported by the existing template or explicit supplementary section numbering.

Do not leave unresolved references.

The purpose is to make it easy for a reviewer to move from a compact main-paper claim to its complete supporting evidence.

## 29. Reviewer-oriented evidence organization

Before finalizing the supplement, ensure that it answers these likely reviewer questions.

**Why not use a ready-action scheduler?**

Provide modeled stress results, all-world feasibility, and the price of additional deadline protection.

**Why not speculate early?**

Provide the matched EarlyCommit intervention, avoided unnecessary expenditure, and actual commitment timelines.

**Does BICAS-VL save expenditure merely by failing or completing less work?**

Provide common-success expenditure comparisons, evidence-completion results, and complete joint-success counts.

**Does verified scheduling introduce unacceptable overhead?**

Provide H2 noninferiority, BICAS-VL/B8 physical latency improvement, and verifier computation distributions.

**Which proposed component produces the benefit?**

Provide release-only, advancement-only, translation-only, full elasticity, and EarlyCommit ablations.

**Is the result specific to a few visual datasets?**

Provide all eight dataset breakdowns and held-out expenditure comparisons.

**Are the findings development-overfit?**

Provide the frozen independent population and exposure reconciliation.

**Are the mathematical deductions valid and useful?**

Provide exact references, symbolic checks, certificates, corruption tests, gap closure, and scoped counterexamples.

**Does the scheduler use future information improperly?**

Provide nonanticipativity analysis, observation semantics, and history-preserving verification.

**What happens when the duration assumptions fail?**

Provide modeled beyond-envelope conditions and physical overrun/recovery records.

**Does the method work on actual AI-generated plans?**

Provide all plan-generation attempts, eligible plans, matched physical execution, and trace-derived case studies.

**Does the method improve unrestricted autonomous agents?**

Provide the complete autonomous evaluation and quantified activation limitation. Explain the scheduling interface's applicability condition.

**Why not use a generic verified optimizer?**

Provide the VTO-Elastic identity results and distinguish the mathematical characterization from an unsupported structural runtime advantage.

**Can the results be reproduced?**

Provide exact numerical definitions, source records, plotting scripts, statistical reproduction procedures, and anonymized reproducibility documentation.

The objective is to include these answers before review, rather than having to reconstruct the evidence during rebuttal.

## 30. LaTeX compilation and page-limit validation

After writing both sections:

1. Compile the existing main-paper LaTeX document using its actual project configuration.
2. Compile the supplementary document.
3. Check the four-page main content limit, excluding references, according to the existing submission template.
4. Inspect the actual rendered layout.
5. Check figure legibility at final printed size.
6. Check table placement and alignment.
7. Check captions, panel labels, and references.
8. Check equations and special characters.
9. Resolve any newly introduced undefined references.
10. Resolve any newly introduced missing citation keys.
11. Resolve overfull boxes that impair readability.
12. Verify that no result or figure has disappeared because of float placement.
13. Verify that the main Results and Discussion section occupies approximately the allocated 1.5 pages.
14. Verify that supplementary references are usable.

If the existing other sections already occupy too much space for the required result coverage, do not silently cut important evidence or compress the template.

Report the precise page-budget problem and recommend which redundant text in other sections could be shortened.

Do not claim successful compilation if the required toolchain is unavailable.

## 31. Anonymity and publication hygiene

The scientific archive contains internal file paths, machine identifiers, historical infrastructure information, and potentially identifying metadata.

Do not include those identifiers in submitted manuscript text, figure labels, supplementary captions, PDF metadata, or public-facing reproduction instructions.

Check generated figures and LaTeX output for:

- Absolute home-directory paths.
- Usernames.
- Hostnames.
- Institution-identifying deployment labels.
- Credentials.
- Private repository URLs.
- Non-anonymized artifact links.
- Identifying PDF metadata.

Retain detailed internal provenance in the private author-review report, not the anonymous publication content.

Do not invent public artifact URLs.

## 32. Final deliverables

Complete:

1. `icaps_27/Sections/result_discussion.tex`
2. `icaps_27/Sections/supplementary_result.tex`
3. Publication-ready figures under `icaps_27/Figures/`
4. Reproducible table and figure generation scripts.
5. A numerical claim-to-source manifest.
6. A private author-review and verification report.

Do not leave placeholder text, TODO comments, fabricated numerical values, incomplete tables, or empty results subsections.

The private report should contain:

- Final executive summary.
- Exact files created and modified.
- Main-paper result inventory.
- Supplementary result inventory.
- Every generated figure and its purpose.
- Every reported numerical claim and authoritative source.
- Numerical recomputation results.
- Statistical estimands and any discrepancies discovered.
- Publication decisions and reasons for moving results to the supplement.
- Material findings that remain unsupported.
- Existing manuscript statements requiring author correction.
- Main and supplementary compilation status.
- Main content page count.
- Approximate Results and Discussion page allocation.
- Anonymity check.
- Remaining scientific or formatting blockers.

Provide a specific final statement identifying whether the Results and Discussion sections are ready for author review.

Do not declare the entire paper scientifically approved while human proof review and closest-prior-art review remain pending.

## 33. Final success criteria

The task is complete only when:

- The main results directly support the research problem and proposed methodology.
- Every principal positive finding is represented accurately.
- The expenditure–latency–feasibility trade-off is clearly demonstrated.
- The matched commitment intervention is included.
- The value of verified deadline protection is explained.
- The benefit of elastic execution is quantified.
- Mathematical validation is connected to the corresponding theoretical contribution.
- Agent-generated plans provide practical agentic evidence.
- Unrestricted agent applicability is correctly scoped.
- The supplement includes complete supporting comparisons and material limitations.
- Every numeric result is traceable to existing frozen evidence.
- All figures are reproducible, readable, and scientifically accurate.
- The manuscript respects the four-page short-paper constraint.
- The LaTeX sources compile or any actual compilation blocker is explicitly documented.
- No new experiments, algorithm changes, or result modifications have occurred.

Most importantly, the completed experimental section must tell one coherent scientific story:

Tool-using AI agents face uncertain future acquisition requirements. BICAS-VL uses information-aware commitment and verified conditional scheduling to avoid unnecessary expenditure, preserve modeled deadline feasibility, and execute efficiently in practical visual investigation workflows.

The results must explain why the method matters, not merely report that experiments were completed.

Use your best scientific judgment, inspect the actual sources carefully, and complete the two LaTeX sections and their publication figures now.