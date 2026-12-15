### 7.2 Preserve the most important scientific findings

While reducing the Results and Discussion section, understand which experimental results are essential to the scientific contribution of BICAS-VL.

Our paper is not primarily about improving visual question-answering accuracy. It addresses how vision-language agents can schedule costly, observation-dependent tool acquisitions under budget, deadline, dependency, and resource constraints.

The experimental results must collectively explain:

- Why information-aware commitment is necessary.
- How it reduces unnecessary acquisition expenditure.
- Why simply waiting for observations is not always sufficient.
- How verified scheduling protects deadline feasibility within the declared model.
- How elastic execution removes unnecessary waiting from conservative verified schedules.
- How these mechanisms operate with real visual tools and agent-generated plans.

Do not remove an important result merely because it requires several lines of explanation.

Instead, identify the most efficient way to communicate it through a table, figure, mathematical expression, or concise paragraph.

The following results deserve particular protection during the revision.

#### A. Main practical scheduling performance

Preserve the real-tool scheduling comparison on both the development and held-out populations.

The principal experiment includes:

- Eight visual benchmarks.
- 64 development investigations.
- 64 held-out investigations.
- Two operating points per investigation.
- 768 development configurations.
- 512 held-out configurations.

The principal findings include:

- 13.8% lower committed acquisition expenditure than Dynamic speculation on the development population.
- 13.3% lower expenditure on the held-out population.
- Substantially fewer unnecessary acquisition credits.
- Failure-aware latency within the prespecified 0.5-second noninferiority margin relative to Ready-action on both populations.
- Comparable joint scheduling success.

Verify these values against the authoritative final experimental records before retaining them.

The surrounding discussion should explain the acquisition–latency–feasibility trade-off rather than repeat every number appearing in Table 1.

Do not claim that BICAS-VL is the fastest or cheapest method overall. Ready-action is slightly cheaper and faster in some comparisons, while lacking the same verified deadline protection.

This distinction is central to our research motivation.

#### B. Matched commitment-timing experiment

Preserve the EarlyCommit comparison because it directly evaluates the information-aware commitment mechanism.

This is not simply another baseline comparison. It is a controlled intervention designed to isolate the consequence of changing when irreversible acquisitions are committed.

The main findings include:

- 72 fewer unnecessary credits on the development population.
- 68 fewer unnecessary credits on the held-out population.
- The corresponding investigation-level wins, losses, ties, and statistical findings.

Do not repeat all the underlying numerical measurements if they are available in a table.

Explain why delaying an acquisition relative to its relevant observation allows the scheduler to avoid unnecessary expenditure.

Preserve the distinction between:

- Total committed expenditure.
- Unnecessary expenditure.
- Joint scheduling success.
- Actual realized commitment-timing contrasts.
- No-contrast controls.

Detailed contrast analysis and individual cases can remain in the supplement.

#### C. Deadline protection under duration stress

Preserve the modeled duration-stress experiment.

This experiment explains why a simple non-speculative scheduling policy is insufficient under tighter timing conditions.

At the full declared conservative duration envelope:

- Ready-action achieves 174/252 joint successes.
- Dynamic speculation achieves 205/252.
- BICAS-VL achieves 252/252.
- Protected verified execution also achieves 252/252.

This experiment is important because the practical value of verification becomes clearer as action durations approach their conservative bounds.

The existing duration-stress figure already communicates much of this information.

Avoid describing every intermediate stress level in the surrounding prose.

Focus on the scientific finding: avoiding speculation entirely can be insufficient when information arrives too late, while verified conditional scheduling retains feasibility under the declared model.

Clearly identify this as a modeled experiment, not a naturally occurring physical stress experiment.

Preserve the distinction between model-relative guarantees and empirical physical duration estimates.

#### D. Elastic execution and component ablation

Preserve the direct comparison between BICAS-VL and Protected verified execution (B8).

This is one of the strongest practical results of the final research.

The principal findings include:

- 73.0% median paired investigation-level reduction in failure-aware latency.
- The corresponding 95% confidence interval.
- Nearly unchanged aggregate acquisition expenditure: 576 versus 575 credits.
- Comparable joint scheduling success: 106 versus 105.
- Identical initial verified witnesses on the tested matched population.

This comparison establishes that much of the original latency penalty arose from conservative execution rather than from the acquisition-planning objective itself.

The modeled component ablation provides further explanation:

| Execution configuration | Mean evidence-ready time |
|---|---:|
| Protected verified execution | 11.44 s |
| Immediate release | 8.45 s |
| Mandatory-action advancement | 2.19 s |
| Suffix translation | 1.98 s |
| All elastic operations | 1.93 s |

Verify the exact ablation definitions and values before editing.

The discussion should explain that suffix translation accounts for most of the recovered waiting, while the full method preserves the complete verified execution contract.

Since the existing figure already reports these measurements, avoid repeating all five numbers in the paragraph.

Keep a concise statement about online verification overhead. This is necessary to establish that the practical latency improvement is not achieved through prohibitively expensive rescheduling.

Detailed verification distributions, accepted-edit counts, and per-wave statistics may remain in the supplement.

#### E. Mathematical validation

Preserve the essential experimental validation of the mathematical framework.

The existing evidence includes:

- 318 exact-reference records.
- 636 strict-below SMT UNSAT queries.
- 479 checked cuts.
- 1,157 verified certificates.
- Improvements to certified expected-objective bounds on conditional scheduling instances.

The main paper should retain enough evidence to establish that the mathematical contribution is independently checked and provides useful scheduling deductions.

However, the main paragraph does not need to describe every intermediate bound variant or every validation statistic if those are presented clearly in the supplement.

Preserve the important distinction between the structural deductions and the combined structural-plus-generic bounding method.

The combined method closing or materially reducing 88 of 106 positive gaps must not be attributed entirely to the proposed structural deductions.

Retain necessary limitations concerning the supported instance classes and finite-capacity guarantees.

#### F. Practical agentic applicability

Preserve the distinction between three different experimental settings:

1. Benchmark-grounded conditional investigations executed with real visual tools.
2. Conditional plans generated directly by vision-language agents.
3. Fully autonomous multi-agent trajectories.

These settings answer different scientific questions and must not be combined into a single claim.

The main scheduling experiments establish the practical cost, latency, and feasibility properties of the proposed scheduling method.

The agent-generated plan experiment establishes that the scheduler can execute eligible conditional plans produced by vision-language agents.

The autonomous trajectory experiment establishes integration feasibility and the current limitations of natural plan generation.

Do not describe these experiments as demonstrating end-to-end improvements when the evidence does not support that conclusion.

Keep a concise but sufficient statement in the main paper about the limited natural activation of the scheduler. Detailed agent accuracy, request counts, trajectory statistics, plan eligibility, and failure categories can remain in the supplement.

This is necessary to preserve the scientific scope of the paper while keeping the main empirical discussion focused on the scheduling contribution.

### 7.3 Improve the connection between experimental findings

Do not treat each experiment as an isolated report.

The Results and Discussion section should develop a continuous argument.

A useful progression is:

First, establish the practical expenditure and latency trade-off using the real-tool comparisons.

Then explain the source of the expenditure savings using the matched commitment-timing experiment.

Next, explain why verified scheduling remains necessary using the duration-stress experiment.

After that, show how elastic execution removes the latency penalty associated with conservative scheduling.

Finally, connect these findings to the mathematical validation and practical agentic applicability.

You may retain the existing organization if it already communicates this progression efficiently.

Do not restructure the entire paper unnecessarily.

The objective is to make each paragraph connect naturally with the preceding finding.

The reader should understand why the next experiment is relevant without requiring a long introductory explanation.

### 7.4 Remove unnecessary repetition

Inspect the current final Discussion paragraph carefully.

Some of its content may repeat findings already explained in the preceding Results paragraphs.

Where appropriate:

- Integrate its important interpretation into the relevant experimental paragraph.
- Remove repeated numerical summaries.
- Avoid explaining the same trade-off multiple times.
- Preserve material scientific qualifications.
- Retain a separate Discussion paragraph only if it contributes additional interpretation.

Do not modify the separate Conclusion section.

### 7.5 Preserve statistical and experimental precision

When shortening the writing, do not remove the information needed to interpret the principal results.

The reader should still understand:

- Which methods are compared.
- What population each result uses.
- What the evaluation metrics mean.
- The units of measurement.
- What constitutes joint success.
- How failure-aware latency is defined.
- What the statistical unit is.
- The relevant confidence intervals and hypothesis tests.
- What the experimental findings actually support.

Detailed derivations and statistical procedures can remain in the supplement.

However, do not leave the main reader unable to interpret the primary table or figure without reading the supplement.

For example, failure-aware latency must not be presented simply as measured execution time because unsuccessful runs receive an analytical penalty.

Similarly, acquisition credits must not be described as the number of tool calls unless that equivalence is established for the particular experiment.

## 8. Improve the naturalness of the scientific writing

The current Results and Discussion and supplementary sections sometimes read like automatically generated research reports rather than a paper written by researchers.

Revise their writing style substantially where necessary.

Use simple, standard academic English.

The objective is not to make the paper informal. It is to make the scientific explanation natural, precise, and easy to follow.

### 8.1 Prefer findings over descriptions

Avoid repeatedly writing sentences that merely describe what a table contains.

For example, a paragraph such as:

"Table 1 presents the experimental results. BICAS-VL achieves lower expenditure than Dynamic speculation. The total expenditure decreases from 668 to 576 credits. The held-out results also show a reduction in expenditure. These results demonstrate the effectiveness of the proposed method."

could communicate its scientific finding more naturally:

"Most of the expenditure savings in Table 1 come from acquisitions that the realized scenario did not require. The same pattern appears in the held-out investigations, suggesting that the savings are not specific to the development population."

This example illustrates the intended writing style. Do not copy it mechanically if the actual surrounding paragraph requires different wording.

Retain exact numerical values when they are essential to the argument.

### 8.2 Avoid report-like sentence patterns

Reduce excessive use of phrases such as:

- "The results demonstrate that..."
- "This experiment was conducted to evaluate..."
- "It is important to note that..."
- "As can be observed from the table..."
- "These findings highlight the effectiveness..."
- "To further validate the proposed methodology..."
- "The comprehensive evaluation confirms..."

These phrases are not prohibited individually, but their repeated use makes the writing predictable and unnecessarily lengthy.

Replace them with direct scientific statements.

For example:

Instead of:

"To further investigate the effectiveness of our proposed elastic execution mechanism, we conducted an additional ablation study."

Write:

"The elastic ablation separates early evidence release from changes to the remaining schedule."

The second sentence provides more information in fewer words.

### 8.3 Maintain a natural research story

Every paragraph should have a clear scientific purpose.

Prefer this structure:

1. Introduce the specific issue being examined.
2. Present the relevant experimental observation.
3. Explain what the observation means for the proposed method.
4. Connect it naturally to the next question when necessary.

Do not force every paragraph to follow identical sentence patterns.

Avoid excessive subsection introductions and concluding summaries.

The reader should feel that the paper develops an argument, rather than reading a collection of independent experiment descriptions.

### 8.4 Keep terminology consistent

Use the existing terminology from the Problem Statement and Methodology.

Do not introduce new terminology merely to make sentences sound different.

Preserve the established names for:

- Acquisitions.
- Observations.
- Compatible scenarios.
- Required action sets.
- Irreversible expenditure.
- Information protection.
- Verified conditional schedules.
- Elastic execution.
- Joint success.
- Evidence-ready latency.
- Failure-aware loss.

Use abbreviations consistently after defining them.

Avoid unnecessarily complex vocabulary.

Simple scientific English is preferable to lengthy formal expressions when both communicate the same meaning.

### 8.5 Do not overcompress the scientific interpretation

Removing redundancy does not mean removing discussion.

The most valuable part of the Results and Discussion section is the interpretation connecting the experimental evidence to our research objective.

Protect this interpretation.

If necessary, remove repeated numerical reporting before shortening the actual scientific findings.

The reader should not need to infer the entire contribution independently from the tables.

## 9. Carefully reconsider the experimental tables and figures in the main paper

Although the current manuscript exceeds the page limit, it may still be possible to improve the quality of the main paper by replacing lengthy text with more informative visual evidence.

You are authorized to modify the organization of experimental tables and figures only where doing so directly addresses the concerns in this prompt.

Do not modify the existing methodology overview figure.

### 9.1 Evaluate the current main results table

Inspect Table 1 in the current manuscript.

It contains the principal development and held-out scheduling comparisons.

Determine whether its current presentation communicates the essential results efficiently.

Consider:

- Whether the column headings are sufficiently clear.
- Whether all units are visible.
- Whether any table column duplicates information that is not needed in the main paper.
- Whether the distinction between the two evaluation populations is clear.
- Whether important comparisons are easy to identify.
- Whether the caption can be shorter without losing necessary definitions.
- Whether detailed supporting metrics can be moved to the supplement.

Do not remove a comparison simply because it is less favorable to BICAS-VL.

If a supporting baseline or metric is moved, ensure that it remains available in the supplementary results and is referenced appropriately.

The main table should allow the reader to understand the acquisition expenditure, deadline success, and latency trade-off.

### 9.2 Evaluate the current experimental figure

The existing experimental figure combines the duration-stress results and elastic-operation ablation.

These are both important because they connect directly to the methodology.

Check whether the figure already provides enough information to replace lengthy descriptions.

If so, shorten the text rather than adding another figure reporting the same information.

You may improve experimental figure layout, captions, legends, or organization if doing so improves scientific clarity or reduces space.

Preserve the underlying data and comparison definitions.

### 9.3 Consider bringing an important supplementary result into the main paper

Review all supplementary experimental results before finalizing the main Results and Discussion section.

Determine whether an existing supplementary table or figure communicates a central scientific finding more clearly than the current text.

Potential candidates include:

- The matched statistical comparison.
- The mathematical bound-improvement results.
- The per-dataset consistency of expenditure savings.
- The robustness of latency noninferiority.
- The contribution of individual elastic execution operations.

Do not automatically add these results to the main paper.

Select an additional result only if it makes the paper substantially more convincing or easier to understand.

For example, a compact table that communicates the three primary hypotheses and their effect sizes might replace several lengthy paragraphs.

Similarly, a carefully selected mathematical validation table could make the theoretical contribution more visible without requiring a long description.

However, these are optional possibilities, not mandatory additions.

Inspect the existing manuscript and decide whether they provide enough additional scientific value to justify their space.

### 9.4 Evaluate the net space benefit

Before introducing a new main-paper table or figure, compare:

- Its rendered space consumption.
- The amount of surrounding text it can replace.
- Its scientific contribution.
- Its readability at the actual column width.
- Whether the same information is already communicated elsewhere.

Do not increase the overall main-paper length merely to add another result.

The objective is to communicate more useful scientific information within the available space.

If the current main figures and tables are already appropriate, retain them and focus on improving the writing.

### 9.5 Make every visual self-contained

Every experimental table and figure should have:

- Clear method names.
- Defined metrics.
- Appropriate units.
- Unambiguous sample sizes.
- Clear distinction between modeled and physical experiments.
- Consistent notation.
- Readable labels.
- A concise, informative caption.

Avoid lengthy captions that repeat the main discussion.

Likewise, avoid surrounding prose that merely repeats the caption.

## 10. Refine the supplementary experimental results

The supplementary material does not have a prescribed page or word limit.

Therefore, do not aggressively shorten it merely to reduce its length.

The objective is to make it scientifically useful, clear, specific, and naturally written.

The supplementary results should provide the detailed evidence that reviewers may need when evaluating the main paper's claims.

They should not read like raw implementation logs or automatically generated experiment reports.

### 10.1 Read every supplementary subsection

Inspect the existing supplementary results from beginning to end.

Pay particular attention to:

- Experimental Design.
- Evaluation Metrics.
- Baselines and Ablations.
- Hyperparameters and Configuration.
- Mathematical validation.
- Duration-stress experiments.
- Elastic execution ablations.
- Native scheduling results.
- Per-dataset analysis.
- Statistical Evaluation and Robustness.
- Verification overhead and integrity.
- Agent-generated plan experiments.
- Autonomous-agent experiments.
- Reproducibility.

Preserve the existing scientific organization wherever it is effective.

Do not unnecessarily rename or rearrange every subsection.

Identify repeated content, excessive descriptions, and unnecessary tables before making changes.

### 10.2 Preserve complete experimental definitions

The supplementary material must remain sufficiently detailed for scientific reproducibility.

Preserve the definitions and configurations for:

- Benchmark populations and question selection.
- Development and held-out separation.
- Investigation and conditional plan construction.
- Number of operating points.
- Scenario definitions and probabilities where applicable.
- Budget construction.
- Deadline construction.
- OP1 and OP2 coefficients.
- Conservative duration calibration.
- Resource capacity.
- Acquisition-credit rules.
- Scheduling parameters.
- Search limits.
- Verification allowances.
- Runtime and tool configurations.
- Baseline implementations.
- Ablation definitions.
- Evaluation metrics.
- Statistical tests.
- Failure accounting.
- Retry accounting.
- Infrastructure exclusions.
- Reproducibility procedures.

Do not remove an experimental parameter because it seems unimportant to the main paper if a reviewer would need it to understand or reproduce the experiment.

### 10.3 Consolidate repeated experimental definitions

Some experimental information may currently appear in multiple supplementary subsections.

For example:

- The operating-point definitions may appear in the design, hyperparameter, and results subsections.
- The acquisition-credit definition may appear in several experiment descriptions.
- Baseline behavior may be explained repeatedly.
- Failure-aware latency may be redefined before multiple tables.
- The investigation-level statistical unit may be described several times.
- The same population sizes may be repeated unnecessarily.

Define these concepts clearly in their appropriate primary subsection.

Then refer back to those definitions when discussing the results.

Do not make readers repeatedly read the same explanation.

At the same time, retain enough context in individual table captions for them to remain interpretable.

### 10.4 Review supplementary tables individually

The supplementary material currently contains numerous tables, including experimental inventories, baseline definitions, configuration parameters, mathematical validation results, modeled stress results, native performance, per-wave statistics, confirmatory tests, sensitivity analyses, verification timings, and autonomous-agent outcomes.

Review every table individually.

For each table, determine:

- What scientific question does it answer?
- Does it support a main-paper claim?
- Does it provide necessary reproducibility information?
- Does it contain useful robustness evidence?
- Does it answer a plausible reviewer question?
- Does another table already provide the same information?
- Are some columns constant or redundant?
- Does it contain internal engineering details that are not useful to a paper reader?

Do not retain a table merely because the experimental software generated it.

A useful supplementary table should have a clear scientific purpose.

### 10.5 Identify possible table consolidation

In the existing supplementary results, examine particularly:

- The experiment inventory and population tables.
- The baseline configuration table.
- The three separate hyperparameter and configuration tables.
- The mathematical gap-closure table and corresponding figure.
- The modeled stress and ablation tables and figures.
- The full native comparison table.
- The per-wave campaign table.
- The confirmatory statistical table.
- The sensitivity analysis table.
- The verification-time table.
- The autonomous-agent comparison table.

These are candidates for critical examination, not automatic removal.

For example:

If two tables describe the same experimental configuration using different formats, combine them.

If a table contains a complete native result and a second table reports only a subset of the same metrics, consider whether the second table is necessary.

If the per-wave table contains primarily operational statistics, consider retaining the meaningful robustness information in a more concise format while preserving full records in the evidence archive.

If a mathematical figure and table report identical information, determine whether both are necessary. Retain both only when they provide complementary analytical value.

Do not remove detailed result tables that reviewers may need to examine the consistency of the findings.

### 10.6 Remove unnecessary internal bookkeeping

The supplementary material is intended for scientific reviewers, not for operating the GPU cluster or maintaining the codebase.

Where unnecessary details appear, consider removing or consolidating:

- Internal run identifiers.
- Temporary directory names.
- Checkpoint-management details.
- Historical launcher failures unrelated to scientific outcomes.
- Repeated engineering status messages.
- Redundant process-management information.
- Internal file naming conventions.
- Archive-management details that do not affect reproducibility.

Retain relevant software revisions, reproducibility instructions, hardware details, audit methodology, and scientific failure-handling procedures.

Do not remove operational evidence when it is necessary to explain an exclusion, missing result, or scientific validity decision.

Preserve all original evidence files in their existing locations.

This task concerns manuscript presentation, not deleting research records.

### 10.7 Preserve reviewer-relevant supporting results

The supplementary material should remain comprehensive enough to answer likely reviewer questions.

In particular, retain evidence addressing:

- Whether the acquisition and scheduling theory is mathematically valid.
- How finite resources affect information availability.
- Whether the certified bounds are sound and useful.
- Whether the practical benefits hold across datasets.
- Whether the findings reproduce on held-out investigations.
- Whether the results depend on the selected budget or deadline regime.
- Whether individual elastic operations contribute differently.
- Whether online verification introduces substantial overhead.
- Whether the method remains valid near the conservative duration envelope.
- What happens when actual durations exceed that envelope.
- How failures and retries affect expenditure.
- Whether failed executions influence the latency comparisons.
- Whether statistical findings remain stable under supported sensitivity analyses.
- Whether the scheduler can execute plans produced by agents.
- How often autonomous agents naturally invoke the scheduler.
- How the experiments can be reproduced.

If these questions are already answered adequately, do not expand the supplement unnecessarily.

The goal is to preserve the useful supporting evidence, not generate new content.

### 10.8 Preserve important negative controls and limitations

The main paper should emphasize the strongest supported scientific contributions.

However, the supplementary material must preserve relevant negative findings and controls.

Do not selectively remove evidence because it is less favorable to the proposed method.

For example, preserve appropriate evidence concerning:

- Comparisons where Ready-action is faster or less expensive.
- The absence of a demonstrated structural advantage over VTO-Elastic.
- The limits of finite-capacity bound improvement.
- Physical duration-envelope violations.
- Limited autonomous conditional-plan generation.
- The absence of established end-to-end accuracy improvements.
- Conditions outside the verified execution assumptions.

These findings need not dominate the discussion.

Present them concisely and in the appropriate experimental context.

A clear distinction between supported claims and unsupported generalizations makes the paper more scientifically credible.

### 10.9 Improve supplementary writing style

Apply the natural writing principles from Section 8 to the supplementary material.

Avoid treating every supplementary experiment as a report that requires:

- A lengthy motivation.
- A repeated setup.
- A description of every table entry.
- A redundant summary.
- A generic statement about the proposed method's effectiveness.

For each experiment, provide only the necessary setup, result, and scientific interpretation.

The supplement can be detailed without being unnecessarily verbose.

Where a table already provides the exact values, explain the pattern or mechanism rather than listing all the values again.

Use complete paragraphs where they improve the flow.

Avoid excessive bullet lists when ordinary scientific prose is clearer.

## 11. Preserve the Supplementary Theoretical Justification

The supplementary theoretical justification is an essential component of the paper.

This revision must not alter the established mathematical theory.

You may make changes necessary to:

- Update equation references.
- Preserve compatibility with merged equation numbers.
- Update affected section references.
- Correct references to reorganized mathematical expressions.
- Remove clearly redundant explanatory prose where this does not affect proof completeness.

Do not independently rewrite the theorem statements, proofs, propositions, mathematical assumptions, or theoretical claims.

Do not introduce new lemmas or theoretical contributions.

Do not strengthen the existing guarantees.

When combining equation references in the main paper, check how those expressions are used in the supplementary proofs.

If two previously independent equation numbers become one grouped number, ensure the supplementary proof can still identify the appropriate mathematical condition unambiguously.

For example, refer to the budget or deadline condition within the grouped equation when necessary, instead of using an ambiguous reference.

Preserve the original mathematical notation wherever possible.

If you discover a substantive mathematical issue, report it separately to the author. Do not silently undertake a new mathematical revision.

## 12. Maintain scientific consistency with the final experimental evidence

Before editing the Results and Discussion or supplementary results, inspect the authoritative final experimental files under:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign/`

Use the final compact scientific evidence archive, statistical summaries, tables, audit reports, and claim-source manifests where available.

Do not rely exclusively on earlier B8 reports or stale B9 executive summaries.

Some reports were written before independent confirmation and the final agentic evaluation. The actual completed results and authoritative records must take precedence.

Preserve the distinctions between:

- Historical B7 and B8 results.
- Final B9 development evaluation.
- Final held-out confirmation.
- Native qualification.
- Modeled stress experiments.
- Historical trace replay.
- Agent-generated conditional plan evaluation.
- Fully autonomous-agent trajectories.

Do not merge results from these populations.

Do not modify a reported value merely to simplify the presentation.

If rounding is necessary, apply it consistently without changing the interpretation.

Preserve exact statistical definitions and denominators.

Do not introduce unsupported superiority claims.

Do not equate a nonsignificant difference with equivalence.

Do not convert modeled guarantees into unconditional physical guarantees.

Do not confuse the expenditure objective with answer accuracy.

Do not claim that a bounded verified search always computes the global optimum.

Do not claim that the human proof review has been completed if it remains pending.

The research is already complete. This is a manuscript refinement task, not another experimental development cycle.

Do not run new experiments, launch GPU jobs, modify the scheduler, or change frozen experimental settings.

## 13. Main-paper page-reduction strategy

The short-paper limit is four pages, excluding references.

Attempt to reduce the main manuscript through the authorized changes.

Use the following priority order.

**First:** Remove unnecessary vertical space associated with separately displayed short equations.

**Second:** Group related mathematical expressions and reduce unnecessary numbering.

**Third:** Shorten repetitive explanations in the Problem Statement and Methodology without losing definitions or methodological meaning.

**Fourth:** Remove redundant numerical descriptions from Results and Discussion.

**Fifth:** Shorten experimental table and figure captions where they contain unnecessary repetition.

**Sixth:** Improve the organization of experimental visual evidence if it provides a genuine space benefit.

**Seventh:** Move detailed supporting experimental descriptions to the appropriate supplementary subsection when they are not essential for understanding the main paper.

Do not achieve the page target by removing central scientific information.

Do not make unauthorized modifications to the abstract, introduction, conclusion, title, or methodology overview figure.

Do not change the official template settings.

Do not manipulate margins, column widths, fonts, line spacing, or page geometry.

Do not use excessive negative vertical spacing to force content into four pages.

Do not make equations or tables unreadably small.

The objective is legitimate editorial compression.

### Important stopping condition

If the manuscript still exceeds four pages after completing the authorized improvements, stop.

Do not proceed to shorten other sections independently.

Do not sacrifice additional mathematical or experimental content merely to achieve the numerical page target.

Instead, report:

- The new scientific-content page count.
- How much space was recovered.
- How much overflow remains.
- Which sections or figures account for the remaining space.
- Possible future reductions that would require author approval.

I will decide what to do in the next revision.

It is acceptable for this revision to finish with a manuscript that remains slightly over four pages.

Preserving important information takes priority over forcing immediate page compliance.

## 14. LaTeX implementation requirements

Make the actual revisions in the manuscript repository:

`/home/ai5377/BITE-harness/icaps_27/`

Locate the relevant files under:

`Sections/`

In particular, inspect the actual filenames used for:

- Problem Statement.
- Methodology.
- Results and Discussion.
- Supplementary Theoretical Justification.
- Supplementary Results.

The known results files are:

`Sections/result_discussion.tex`

`Sections/supplementary_result.tex`

The theoretical justification may use the existing filename and extension already included by the manuscript.

Do not rename files unnecessarily.

If you generate or reorganize experimental figures, use:

`/home/ai5377/BITE-harness/icaps_27/Figures/`

Preserve the existing methodology overview figure, including `bicas_vl_overview.pdf` if that is the file currently used.

Do not overwrite or redesign it.

Use appropriate LaTeX mathematical environments to improve the presentation.

Ensure that:

- Equation groups fit within the column width.
- Mathematical symbols remain consistent.
- Tables fit within the intended column or page width.
- Figure captions remain readable.
- All figure files exist.
- No duplicate labels are introduced.
- All references resolve correctly.
- The manuscript remains anonymous.
- Existing citations remain valid.
- The official AAAI template remains unchanged.

Only modify the main document if a narrowly necessary change is required for an authorized experimental table, figure, or cross-reference adjustment. Otherwise, preserve it.

Do not change the existing combined main-paper and supplementary-document arrangement.

I will handle separate supplementary submission manually if required.

## 15. Compile and inspect the revised manuscript

Before making changes, preserve the existing manuscript state and record the current page count where compilation is available.

After completing the revision, compile the manuscript using the existing official toolchain.

Prefer pdfLaTeX with the current AAAI template.

Inspect the rendered PDF rather than relying exclusively on word counts.

Specifically check:

- The page on which scientific content ends.
- The actual space occupied by the Problem Statement.
- The actual space occupied by the Methodology.
- The Results and Discussion length.
- Mathematical equation spacing.
- Table and figure placement.
- Column overflow.
- Undefined references.
- Undefined citations.
- Duplicate labels.
- Missing figures.
- Unreadable table or equation text.

Verify that the grouped equations genuinely recover space.

Check whether a table or figure relocation has inadvertently increased the total page count.

If appropriate, perform additional refinement within the authorized scope.

Do not continue reducing scientific substance simply because the compiled page count remains above four.

If pdfLaTeX is unavailable on PI, use the existing preview workflow only if appropriate.

Clearly distinguish an approximate preview from an official template compilation.

Do not claim that the four-page requirement has been verified under the official toolchain when it has not.

## 16. Final verification of protected files

Before finishing, verify that the following remain unchanged:

- Abstract.
- Introduction.
- Conclusion.
- Paper title.
- Methodology overview figure.
- Official LaTeX template and style settings.
- Frozen mathematical research evidence.
- Frozen experimental results.
- B9 implementation.

Use the initial repository state, file hashes, or a suitable diff to check this.

Do not revert unrelated existing author changes.

Do not modify the parent BITE-harness repository.

Remember that `icaps_27` is its own cloned Git repository.

Do not commit or push changes without my explicit instruction.

## 17. Provide a concise revision report

After completing the actual manuscript changes, provide a clear report for the author.

The report should include the following.

### A. Page reduction

Report:

- Original scientific-content page count.
- Revised scientific-content page count.
- Approximate space recovered.
- Whether the paper now fits four pages.
- Remaining overflow, if any.
- Compilation method used.

Where possible, provide a compact before-and-after comparison for the modified sections.

### B. Mathematical presentation

Report:

- Original and revised numbered equation counts.
- Which mathematical definitions were moved inline.
- Which equations were grouped.
- Which unnecessary equation numbers were removed.
- Whether every original mathematical relationship remains present.
- Whether supplementary theoretical references remain correct.

### C. Results and Discussion

Summarize:

- Which redundant explanations were shortened.
- Which principal findings were retained.
- Which supporting details were moved to the supplement.
- How the narrative was improved.
- Whether the main tables or experimental figures changed.
- Why any such changes improve scientific communication.

### D. Supplementary refinement

Summarize:

- Tables retained.
- Tables combined or shortened.
- Redundant columns removed.
- Unnecessary explanatory content removed.
- Repeated definitions consolidated.
- Important reviewer-relevant evidence preserved.

For each removed or consolidated table, provide a brief reason.

Identify where its scientifically important information remains available.

### E. Scientific consistency

Confirm:

- No experimental results were changed.
- No important scientific claims were lost.
- All retained claims agree with the authoritative evidence.
- No unsupported claims were introduced.
- Mathematical assumptions and proofs remain unchanged.
- All affected cross-references remain valid.

Report any scientific inconsistency you discovered but did not modify because it was outside the authorized scope.

### F. Modified files

List every file modified or created.

Confirm that the protected sections and methodology figure remain unchanged.

If the manuscript remains over four pages, identify possible next-step reductions separately.

Do not automatically implement them.

## 18. Final instructions

Use your own editorial and scientific judgment within the specified scope.

Do not mechanically shorten sentences without understanding their purpose.

Do not mechanically remove equations because there are too many numbers.

Do not remove tables merely because the supplement is long.

Do not assume that every existing paragraph or table is necessary.

Your objective is to communicate the same scientifically important information more efficiently, naturally, and clearly.

The revised manuscript should remain closely aligned with the original BICAS-VL motivation, methodology, mathematical justification, and completed experimental evidence.

The Results and Discussion should tell a coherent scientific story rather than repeatedly describe measurements already available in tables.

The supplementary material should remain detailed enough for reviewers while avoiding unnecessary bookkeeping, repetitive definitions, and report-like writing.

Preserve all important information even if the requested changes are insufficient to meet the four-page limit.

Complete the actual LaTeX revisions, compile and inspect the manuscript where possible, verify the changes, and provide the revision report.

Do not proceed beyond this authorized revision scope.

I will review the resulting manuscript and provide the next instructions if further changes are necessary.
