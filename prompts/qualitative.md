# Task: Agentic Qualitative Results and Visual Execution Case Studies for BICAS-VL

## 1. Research context and objective

You are acting as a senior researcher in agentic AI, vision-language models, automated planning and scheduling, and scientific visualization.

We are preparing the final version of our ICAPS 2027 short paper:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

The quantitative experiments, mathematical validation, methodology, and principal scientific results have already been completed.

However, the current manuscript lacks qualitative results that show how our proposed methodology works inside a practical vision-language agent.

Your task is to investigate the existing experimental evidence, reconstruct meaningful agent execution examples, perform limited additional qualitative executions if necessary, generate publication-quality visualizations, and write a complete supplementary qualitative results section.

The required LaTeX output is:

`/home/ai5377/BITE-harness/icaps_27/Sections/qualitative_result.tex`

Store the publication figures in:

`/home/ai5377/BITE-harness/icaps_27/Figures/`

The qualitative section will appear in the supplementary material. There is no strict page limit for this section, but unnecessary examples, repetitive visualizations, and lengthy raw transcripts should be avoided.

The objective is not simply to demonstrate that a vision-language agent can solve visual questions using tools.

The objective is to demonstrate how BICAS-VL addresses the specific scheduling problems motivated, formulated, and evaluated in our paper.

## 2. Understand the complete paper before selecting examples

Read the current complete manuscript in:

`/home/ai5377/BITE-harness/icaps_27/`

Read the actual LaTeX source files, the compiled PDF where available, and the supplementary material.

Pay particular attention to:

- Abstract.
- Introduction.
- Problem Statement.
- Methodology.
- Information-Aware Acquisition Reasoning.
- Verified Conditional Scheduling.
- Information-Protected Elastic Execution.
- Results and Discussion.
- Theoretical Justification.
- Supplementary Experimental Results.
- Agent-Generated Plans.
- Autonomous Agent Trajectories.
- Limitations and Reproducibility.

Understand the connection between these sections.

Our entire research is motivated by a practical agentic AI problem: an agent needs to acquire visual evidence under limited time, irreversible acquisition budgets, and shared computational resources.

The necessity of some actions becomes known only after earlier observations.

Waiting can avoid unnecessary expenditure but may make an evidence deadline infeasible. Speculating can protect the deadline but may waste acquisition credits. Resource contention can delay the observations required for informed decisions. Conservative verified execution can also introduce unnecessary waiting when real tools finish early.

Our methodology addresses these connected problems.

Every selected qualitative example should demonstrate at least one of these issues through a real visual investigation or a clearly identified benchmark-grounded modeled execution.

Do not treat the scheduling methodology as an abstract algorithm disconnected from the vision-language agent.

The reviewer should be able to follow the connection:

Visual question → agent's investigation plan → tool acquisitions → observations → scheduling decisions → acquired evidence → agent's final answer.

## 3. Study the original OpenVLHarness qualitative presentation

Read the original OpenVLHarness paper:

https://arxiv.org/pdf/2610.26860

An alternative HTML version is available at:

https://arxiv.org/html/2610.26860v1

Study Figure 3 and Appendix F, particularly the qualitative examples involving:

- Grounding and object counting.
- Zooming into small image regions.
- Combining grounding, crops, and OCR.
- Depth estimation.
- Camera pose and spatial reasoning.
- Multi-image reasoning.
- Reusing intermediate visual evidence.

Observe how the original paper presents:

- The original input image.
- The exact user question.
- Why the question requires tools.
- The sequence of tool calls.
- The arguments supplied to tools.
- The intermediate tool-generated images.
- The information returned to the agent.
- The use of acquired evidence in later actions.
- The final answer and ground truth.
- A short interpretation of the trajectory.

This is a useful presentation reference.

However, do not simply reproduce their structure or reuse their qualitative results as evidence for BICAS-VL.

OpenVLHarness primarily demonstrates how visual agents acquire and compose evidence. Our research demonstrates how these acquisitions should be scheduled when their necessity is uncertain and their execution consumes limited resources.

Our examples must therefore add the scheduling dimension:

- When an action becomes available.
- When an action is required.
- When an observation resolves uncertainty.
- When a speculative acquisition is necessary.
- When an unnecessary acquisition can be avoided.
- How the acquisition budget changes.
- How resource occupancy affects execution.
- How early tool completion changes the remaining schedule.
- Which timing changes are accepted or rejected.
- When sufficient evidence becomes available.

The qualitative results must be more specific to our methodology than the qualitative results of the original paper.

## 4. Inspect the existing research evidence and implementation

The final experimental evidence is located under:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign/`

Inspect the final compact scientific evidence archive, complete campaign directories, execution records, scheduling traces, verification receipts, experiment reports, and claim-source manifests.

Also inspect relevant historical research directories when needed to understand the mathematical examples and existing trajectory-export infrastructure.

Locate the final B9 implementation and the exact frozen source revision used by the completed experiments.

The final research evidence takes precedence over earlier B7 or B8 development results.

Locate all available records containing:

- Benchmark images.
- Original questions.
- Ground-truth answers.
- Agent prompts and visible responses.
- Generated conditional investigation plans.
- Template-generated investigation plans.
- Tool arguments.
- Tool outputs.
- Intermediate image artifacts.
- Multimodal memory updates.
- Action dependencies.
- Guard definitions.
- Observation outcomes.
- Realized scenarios.
- Tool dispatch timestamps.
- Tool completion timestamps.
- Evidence-adoption timestamps.
- Resource occupancy.
- Acquisition expenditure.
- Remaining budget reservations.
- Root verified schedules.
- Runtime schedule modifications.
- Verification receipts.
- Rejected timing edits.
- Recovery events.
- Final answers and scoring outcomes.

Inspect the actual schema and implementation rather than assuming filenames or record formats.

The current supplementary Reproducibility section notes that compact autonomous trajectory records omit raw images and message arrays.

Therefore, investigate whether the original full campaign records retain these artifacts elsewhere.

Do not assume that all necessary visual evidence exists inside the compact archive.

If an artifact is missing, determine whether it can be recovered from the original records, reconstructed deterministically, or regenerated through a controlled execution.

## 5. Preserve the distinction between experimental settings

This requirement is essential.

Our current paper contains three different practical evaluation settings and a modeled scheduling evaluation.

### Setting A: Benchmark-grounded conditional investigations

These are real visual questions paired with conditional investigation plans produced by the frozen template generator.

The associated tools execute physically on the visual reasoning system.

These experiments support the principal acquisition expenditure, scheduling latency, and commitment-timing findings.

They must not be described as fully autonomous agent-generated plans.

### Setting B: Agent-generated conditional plans

These plans were generated directly by the vision-language agent through targeted plan elicitation.

The current paper reports 13 eligible plans from 64 questions, executed by five methods at two operating points.

These examples are particularly valuable because they demonstrate the scheduler operating on actual plans generated by an agent.

However, they must be identified as targeted plan elicitation rather than spontaneous autonomous planning.

### Setting C: Fully autonomous agent trajectories

These are the natural agent execution experiments.

The current paper reports one BICAS-VL activation across 64 autonomous questions, and that activated plan was nonconditional.

Do not describe the agent-generated conditional plan experiment as evidence of frequent natural autonomous activation.

Do not claim that the current autonomous results establish improved end-to-end accuracy or latency.

### Setting D: Modeled scheduling and duration-stress replay

These experiments evaluate scheduling decisions under declared durations, resource capacities, and observation scenarios.

When a real benchmark image and question are associated with a modeled schedule, the visual problem remains real, but the scheduling timeline must be labeled modeled.

Do not present modeled duration stress or counterfactual scenarios as physically observed tool executions.

Clearly identify the evidence setting for every qualitative example.

Use these distinctions consistently in figure captions, case-study descriptions, tables, and conclusions.

## 6. Build a qualitative case-selection inventory

Before writing the supplementary section, inspect the available experimental records and construct a private candidate-case inventory.

For each candidate record, identify:

- Dataset and question identifier.
- Experimental population.
- Plan source.
- Operating point.
- Available comparison methods.
- Number and types of tool actions.
- Number of observation-dependent branches.
- Whether the plan includes independent actions.
- Whether it contains a guarded acquisition.
- Whether a speculative acquisition was dispatched.
- Whether an unnecessary acquisition was avoided.
- Whether elastic edits were accepted.
- Whether an edit was rejected.
- Whether resource contention affected scheduling.
- Whether sufficient evidence was obtained.
- Whether the final answer was correct.
- Whether all required visual artifacts are available.
- Whether complete scheduling evidence is available.
- Which methodological contribution the case illustrates.

Use this inventory to select examples.

Do not select examples only because BICAS-VL achieves a favorable numerical result.

Select cases because they provide a clear explanation of the research problem and the corresponding solution mechanism.

Prefer examples that:

1. Contain a meaningful visual question.
2. Require multiple tool acquisitions.
3. Include useful intermediate visual evidence.
4. Have a nontrivial dependency or conditional structure.
5. Provide a clear, auditable scheduling comparison.
6. Demonstrate a specific methodological principle.
7. Can be understood without reading extensive raw logs.

Include at least one relevant no-improvement or limitation case so that the qualitative section accurately communicates where our method is useful and where its benefit is limited.

State explicitly that the examples are purposively selected illustrations, not a representative random sample or a new statistical evaluation.

## 7. Methodological coverage of the qualitative results

The examples should collectively cover the following research questions.

You do not need to create a separate example for every item if one case naturally demonstrates multiple mechanisms.

Likewise, do not force a particular mechanism into an example when the execution records do not support it.

### Case 1: Observe early and avoid unnecessary acquisitions

Find a benchmark-grounded visual investigation where the necessity of a follow-up acquisition depends on an initial observation.

Potential benchmarks include CountQA and FSC-147.

A suitable case may involve:

- Initial grounding.
- Object localization or counting.
- A conditional focused-grounding or inspection action.
- An observation showing that the follow-up acquisition is unnecessary.

Show the original image and question.

Show the actual grounding output, including bounding boxes or masks.

Explain what information the initial observation provides.

Compare the behavior of BICAS-VL with Dynamic speculation.

The main question is:

Why does one scheduler acquire evidence that the realized scenario does not require, while BICAS-VL avoids that expenditure?

Show the relevant action starts, observation completion, committed credits, and final evidence.

If both methods answer correctly, retain that fact. The scientific benefit is avoiding unnecessary expenditure, not necessarily changing answer accuracy.

Do not invent an additional tool action merely to create a clearer example.

### Case 2: Observation-dependent zooming, cropping, and OCR

Find a visually difficult inspection task where detailed image examination is needed conditionally.

Potential benchmarks include V*Bench and FREAK-MCQ.

A strong example may require reading small text, inspecting an object part, or distinguishing visually similar objects.

The trajectory should ideally include some combination of:

- Grounding or initial inspection.
- Region selection.
- Zooming or cropping.
- OCR or further grounding.
- Evidence interpretation.

Show the full input image.

Clearly mark the exact region selected by the agent.

Show the actual cropped or zoomed image returned by the tool.

If OCR follows, show the actual input provided to OCR and the relevant recognized text.

If a crop or zoom is avoided, explain why the observation made that acquisition unnecessary.

Compare BICAS-VL with EarlyCommit where suitable.

Because EarlyCommit retains the same scheduler and changes the commitment timing, this comparison can illustrate the contribution of delayed irreversible commitment more directly than a comparison with a substantially different scheduler.

If possible, select an example with a confirmed commitment-timing contrast rather than a no-shift control.

Explain:

- When the informing observation became available.
- When the optional acquisition was scheduled.
- Whether the optional acquisition was dispatched.
- Whether its cost became irreversible.
- Whether its output was needed.
- How delaying the acquisition changed expenditure.

Do not claim that an already dispatched acquisition can be canceled without cost.

### Case 3: Necessary speculation under a tight evidence deadline

Find an investigation where waiting until every relevant observation completes would prevent the agent from obtaining required evidence by the deadline.

Potential examples may come from spatial reasoning, multi-image reasoning, or detailed inspection.

The central research question is:

When must the agent execute an uncertain acquisition before knowing whether it will be required?

Show the conditional plan, the relevant observation, and the action whose latest feasible start occurs before sufficient information becomes available.

Use the paper's notation where relevant:

- Acquisition budget \(B\).
- Evidence deadline \(D\).
- Required acquisition set \(\mathcal{M}_\omega\).
- Observation distinction time \(\delta\).
- Latest permissible start \(L^*\).

Show the relevant information and timing relationship visually.

Compare Ready-action, Dynamic speculation, and BICAS-VL where matched evidence exists.

The example should make clear that our method is not simply designed to avoid all speculation.

It performs or retains speculative acquisitions when they are necessary for verified deadline feasibility.

If this behavior appears only in the modeled duration-envelope experiment, present the example as a modeled scheduling replay of a benchmark-grounded investigation.

Do not search indefinitely for a physical deadline contrast that may not exist in the completed population.

If the physical execution is fast enough that all methods succeed, report that honestly and use the modeled replay to explain the scheduling tension.

Show the difference between an actual observed execution and the modeled deadline condition.

### Case 4: Shared resources and delayed information availability

Find a case that illustrates the role of shared resource capacity in our formulation.

The example should show how competition for a GPU, worker, or tool service can affect the time at which information becomes available.

A useful example may include independent perception actions alongside an informative observation, with some actions sharing a resource pool.

Show:

- The visual investigation.
- The relevant tool actions.
- Their actual declared resource demands.
- Which actions cannot overlap.
- How the resource ordering affects the observation's availability.
- How this influences a conditional acquisition decision.

Where supported, show the capacity-conditioned acquisition-forcing relationship:

Resource contention → later observation → later scenario distinction → earlier necessary commitment.

Be careful about the evidence source.

If the complete real-tool campaign contains a suitable observed contention case, use it.

If it does not, use a benchmark-grounded modeled replay or the existing verified resource-contention example from Appendix A.3.

A theoretical or modeled illustration is acceptable if clearly labeled.

Do not invent a physical resource conflict or claim that a theoretical bound was responsible for an observed runtime improvement without supporting records.

Do not claim general finite-capacity optimality.

### Case 5: Information-protected elastic execution

Select a matched native BICAS-VL and Protected verified execution comparison that clearly shows the benefit of elastic execution.

This should be one of the most visually informative examples.

The current paper establishes that B8 and BICAS-VL start from identical verified root witnesses on the tested development plan points.

Find a suitable case where:

- A tool completes earlier than its conservative duration.
- The original verified schedule retains idle time.
- BICAS-VL releases legally usable evidence.
- An accepted translation or advancement removes unnecessary waiting.
- The remaining continuation is independently verified.
- The information protection of unresolved acquisitions is preserved.

Show the original conservative schedule and the actual execution schedule.

Use aligned time axes to compare Protected verified execution and BICAS-VL.

Indicate the following where available:

- Planned action starts.
- Actual action starts.
- Conservative action durations.
- Actual completion times.
- Evidence-adoption events.
- Accepted timing edits.
- The deadline.
- Final evidence-ready time.
- Total committed credits.

If the trace contains a rejected timing edit, show it separately and explain the actual rejection reason.

Do not manufacture a rejected edit for illustrative convenience.

When an unresolved speculative acquisition is involved, show the information lead:

\[
\Delta^\sigma_\omega(p,a)
=
s^\sigma_a(\omega)-s^\sigma_p(\omega).
\]

Show how the accepted edit preserves this protection where applicable.

Use the actual definitions and assumptions in Section 3.3 and Appendix A.5.

The interpretation should explain how the same verified scheduling objective can be executed with less physical waiting.

Do not imply that every individual action becomes faster. The principal improvement is often the removal of unnecessary idle time between actions.

### Case 6: Conditional plans generated by an actual vision-language agent

This case is especially important for demonstrating the connection between the mathematical scheduling method and practical agentic AI.

Inspect the 13 eligible agent-generated plans reported in Appendix O.

Find the most informative examples among those plans.

In particular, investigate the multi-image plan for which the manuscript reports:

- Protected verified execution: 5.44 s evidence-ready time at both operating points.
- BICAS-VL: 0.78 s and 0.82 s evidence-ready time.

Retrieve its exact benchmark, question, input images, generated plan, tool calls, observations, verification receipts, and final answers.

Verify the reported measurements and the actual causal mechanism before presenting the case.

Do not assume the exact benchmark or visual task from the numerical result alone.

This case should ideally show the complete agentic workflow:

1. The original visual question and input images.
2. The agent's generated conditional investigation plan.
3. The independent and dependent tool actions.
4. The observation outcomes.
5. BICAS-VL's verified scheduling decisions.
6. Intermediate visual artifacts.
7. The evidence delivered to the agent.
8. The agent's final answer, if recorded.
9. The comparison with Protected verified execution.

Also investigate the three generated plans on which EarlyCommit incurred unused speculative expenditure.

One of them may provide a useful second example demonstrating that commitment protection operates on agent-generated plans, not only template-generated benchmark investigations.

If these cases overlap meaningfully with earlier examples, combine them rather than presenting repetitive trajectories.

Clearly identify targeted plan elicitation.

### Case 7: Recovery, no-improvement cases, and autonomous limitations

Select one or more concise examples illustrating the boundaries of the methodology.

Possible cases include:

- An action exceeding its declared duration envelope.
- A required tool failing to return usable evidence.
- A verified continuation becoming invalid.
- A candidate timing edit being rejected.
- A plan for which Ready-action already performs efficiently.
- An autonomous trajectory in which no eligible conditional plan is declared.

The recovery case should show what happens when an assumption underlying the verified schedule no longer holds.

If an overrun triggers budget-protected recovery, show:

- The affected tool.
- Its modeled duration.
- Its actual duration or detected exceedance.
- The event that triggered recovery.
- The remaining acquisition budget.
- The resulting recovery decision.
- The actual final outcome.

Do not imply that recovery necessarily preserves the original deadline guarantee.

The autonomous example should help explain why the current scheduler cannot improve all agent trajectories.

The current paper reports rare natural activation, and its single activated autonomous plan is nonconditional.

Show an actual autonomous trajectory where possible, clearly distinguishing the actions selected by the agent from any scheduling functionality exercised by BICAS-VL.

A concise limitation example is scientifically useful because it demonstrates the conditions under which the proposed methodology can act.

Do not make the limitation cases unnecessarily long.

## 8. Cover diverse visual tasks without unnecessary repetition

The current paper uses eight visual benchmarks:

- CountQA.
- FSC-147.
- V*Bench.
- FREAK-MCQ.
- SparBench-Tiny.
- ERQA.
- MMSI-Bench.
- MindCube-Tiny.

Verify the exact dataset names used in the current repository and manuscript.

Review examples across all available benchmarks before choosing the final qualitative cases.

Aim for diversity across the principal task families:

- Grounding and counting.
- Fine-grained inspection and OCR.
- Spatial and depth reasoning.
- Multi-image reasoning.

You do not need to include one example from every dataset.

If two examples demonstrate essentially the same scheduling behavior, retain the one with clearer visual evidence and better-supported execution records.

Prefer approximately six to eight distinct cases in total, but this is an editorial guideline rather than a fixed requirement.

A smaller collection of well-supported and complementary examples is better than a large collection of repetitive examples.

## 9. Design the qualitative section around complete agentic execution

Every principal example should explain the role of the agent, not merely show a standalone scheduling timeline.

Use the following components as appropriate.

### A. Visual task

Show:

- Dataset name.
- Original image or images.
- Exact benchmark question.
- Answer choices, if needed to understand the task.
- Ground-truth answer, where available.
- Acquisition budget and evidence deadline.

Briefly explain why additional evidence is useful for answering the question.

Do not insert a lengthy generic explanation of the benchmark.

### B. Investigation plan

Show the declared plan using a compact conditional action graph.

Each action should have a consistent identifier, such as \(a_1\), \(a_2\), or \(p\) for an informing probe.

Show:

- Tool names.
- Precedence dependencies.
- Independent actions.
- Conditional actions.
- Observation guards.
- Required evidence paths.
- Relevant scenario alternatives.

Use actual plan definitions.

Do not add edges or dependencies that were absent from the executed plan.

Clearly distinguish declared alternative actions from actions that actually executed.

Where the plan is template-generated, say so.

Where the plan is generated by the agent, use the actual generated plan.

### C. Agentic tool execution

Show the meaningful execution steps in their actual order.

When tools run concurrently, do not present their actions as a falsely sequential trajectory.

Each important action should identify:

- The tool.
- Its relevant input.
- Its output.
- The observation obtained.
- Its role in the investigation.

Where relevant, show the actual agent's visible response or plan declaration.

Long reasoning transcripts are not necessary.

If you provide a short explanation of why an action matters, identify it as an author summary rather than presenting it as verbatim agent reasoning.

Do not fabricate internal agent thoughts, decisions, or messages.

### D. Scheduling decisions

Connect the visual execution to the proposed methodology.

Show the relevant scheduling event, such as:

- Launching an informative observation.
- Reserving acquisition credits.
- Deferring a speculative acquisition.
- Resolving an observation guard.
- Canceling a not-yet-dispatched optional action.
- Launching a necessary speculative action.
- Releasing completed evidence.
- Translating the unstarted schedule.
- Advancing a universally required ready action.
- Verifying a candidate continuation.
- Rejecting an invalid edit.
- Triggering budget-protected recovery.

Explain the decision using the actual recorded state and decision reason.

### E. Final evidence and answer

Show the final evidence provided to the vision-language agent.

Where available, report:

- The actual final answer.
- The ground-truth answer.
- Answer correctness.
- Joint scheduling success.
- Committed acquisition expenditure.
- Unnecessary acquisition expenditure.
- Evidence-ready latency.
- Answer-ready latency, if recorded.

Keep these metrics separate.

An investigation may achieve scheduling success while the final answer is incorrect.

Likewise, a correct answer does not prove that budget and evidence-deadline requirements were satisfied.

### F. Scientific takeaway

End each principal case with a short paragraph explaining what it illustrates about BICAS-VL.

Focus on the actual methodological finding.

Do not repeatedly summarize the entire framework after every example.

## 10. Show intermediate visual artifacts clearly

This is one of the most important requirements.

Whenever an agent action transforms, examines, or produces an image, the qualitative results must make that transformation understandable.

Do not simply list:

"Tool: Zoom_In_Tool"

or:

"Tool: Visual_Grounding_Tool"

without showing the relevant visual evidence.

### 10.1 Zoom and crop operations

For every scientifically relevant zoom or crop:

- Show the parent image.
- Mark the region selected by the tool.
- Connect the selected region to the resulting crop using an arrow or callout.
- Show the actual resulting image.
- Preserve its aspect ratio.
- Identify the source image when multiple input images exist.
- Show the relevant region coordinates when useful.
- Identify which subsequent action consumes the crop.

Where an agent performs a crop of an earlier crop, show the relationship between the intermediate image handles.

If needed, reconstruct the crop region in original-image coordinates.

Verify all coordinate transformations.

Do not draw a misleading crop region because the displayed image has been resized.

If the tool crop is unavailable but can be reconstructed exactly from recorded coordinates and preprocessing rules, label it as a reconstructed crop.

If exact reconstruction is not possible, do not present an approximate crop as the original tool output.

### 10.2 Visual grounding

Show the actual bounding boxes, segmentation masks, or grounding overlays.

Use the original tool outputs where available.

If reconstructing an overlay from recorded detection coordinates or masks, identify it as an author-rendered visualization of recorded outputs.

Where relevant, show:

- The grounding query.
- The number of detections.
- The object region relevant to the question.
- Whether the observation guard resolves successfully.
- Whether additional inspection becomes necessary.

Do not add detections that were not returned by the tool.

Do not manually correct an inaccurate grounding result to make the trajectory appear successful.

### 10.3 OCR

Show the image or crop that was actually passed to OCR.

Show the relevant recognized text beside it.

Where available, mark the corresponding detected text region.

If the OCR output is incorrect or incomplete, preserve that result.

Show whether the subsequent investigation compensates for the error.

Do not silently substitute the ground-truth text for the actual recognized text.

### 10.4 Depth estimation

Show the original image and the corresponding depth output.

Use a readable depth-map visualization.

If the backend returns numerical depth arrays rather than a rendered image, generate a visualization directly from the recorded array.

Indicate whether the map represents relative or metric depth.

Do not label relative depth values as physical distances.

Where the agent compares grounded objects using depth, show the relevant regions and the recorded measurements.

### 10.5 Camera pose and multi-image reasoning

Where the selected case uses multiple images, show all images necessary to understand the relevant question.

Use consistent image identifiers.

Where camera-pose evidence is available, show the actual coordinate relationships or relevant rendered output.

Do not create visually impressive 3D reconstructions unless the executed tools actually provide the data needed to support them.

For multi-image comparisons, make it clear which observations and tool outputs belong to which source image.

### 10.6 Other visual artifacts

For any other visual transformation used by the selected plan, show the actual input–output relationship where it helps explain the scheduling problem.

Do not include intermediate images that contribute no relevant evidence or methodological understanding.

The goal is to make the evidence-acquisition process transparent, not to maximize the number of displayed images.

## 11. Design matched baseline comparisons

A qualitative result becomes more scientifically useful when the reviewer can see what changes between scheduling methods on the same task.

Wherever possible, compare methods using:

- The same benchmark question.
- The same input images.
- The same declared investigation plan.
- The same operating point.
- The same acquisition budget.
- The same evidence deadline.
- The same tool configurations.
- The same resource model.

Inspect whether the realized observation outcomes are also matched.

For physical executions, tool durations and outputs may differ.

Do not hide these differences.

If the comparison uses independent physical executions, identify it accordingly.

If it uses deterministic replay with identical tool outcomes and durations, identify it as replay.

Use the most relevant comparison for each mechanism:

| Research mechanism | Preferred comparison |
|---|---|
| Avoiding unnecessary acquisition | Dynamic speculation vs. BICAS-VL |
| Commitment timing | EarlyCommit vs. BICAS-VL |
| Deadline protection | Ready-action vs. BICAS-VL |
| Elastic execution | Protected verified execution vs. BICAS-VL |
| Agent-generated execution | Matched methods on the same eligible generated plan |
| Runtime limitations | Actual recovery or no-improvement control |

Do not include all baselines in every qualitative figure.

Two or three appropriately chosen methods are usually sufficient.

The quantitative sections already report the complete aggregate baseline comparisons.

The qualitative section should explain mechanisms rather than reproduce aggregate evaluation tables.

## 12. Create scheduling visualizations from actual execution records

For the principal examples, generate compact Gantt-style or event-based scheduling timelines.

Use the same visual conventions across cases.

The timelines should distinguish:

- Mandatory observations.
- Required evidence acquisitions.
- Optional or guarded acquisitions.
- Speculative acquisitions.
- Planned but unexecuted actions.
- Actual action execution.
- Conservative duration envelopes.
- Actual completion events.
- Observation resolution.
- Evidence adoption.
- Resource occupancy.
- Relevant timing edits.
- The evidence deadline.

Where useful, include the following markers:

- \(B\): acquisition budget.
- \(D\): evidence deadline.
- \(\delta\): relevant observation or scenario-distinction time.
- \(L^*\): latest permissible start.
- \(\Delta\): protected information lead.

Use these mathematical symbols according to their definitions in the actual paper.

Do not force every symbol into every figure.

Do not label an arbitrary planned start as \(L^*\) unless a corresponding valid latest-start deduction exists.

Do not conflate observation completion with scenario resolution if the trace shows that additional observations are required.

Do not conflate physical tool completion with legal evidence adoption.

For elastic execution figures, distinguish:

- The original verified root witness.
- The incumbent continuation.
- The candidate timing transformation.
- The accepted final continuation.
- The actual physical execution.

Where the trace permits, show a small annotation describing why an action moved or did not move.

For example:

- Observation resolved.
- Optional action omitted.
- Required action advanced.
- Suffix translated.
- Information lead preserved.
- Edit rejected.
- Duration overrun.

These labels should correspond to actual recorded decisions.

Do not infer that a particular theoretical certificate caused a runtime decision unless the implementation records that relationship.

## 13. Show acquisition expenditure and budget decisions

Because acquisition expenditure is a principal research objective, selected cases should visually explain how the budget evolves.

A useful representation could show the committed expenditure at important decision epochs.

Where records support it, distinguish:

- Committed credits.
- Remaining credits.
- Credits reserved for unresolved obligations.
- Unnecessary committed credits.
- An avoided not-yet-committed acquisition.

Use the actual accounting convention in the paper.

Credits are logical acquisition charges, not monetary costs.

A dispatched action can consume credits even if its output is ultimately unused or the tool attempt fails.

Retries must be accounted for according to the frozen evaluation rules.

An unused speculative acquisition must remain charged.

A canceled action that was never dispatched may avoid expenditure.

Budget reservation is not itself committed expenditure.

These distinctions should be visible in the qualitative examples where relevant.

Do not use a misleading budget graphic that treats reserved credits, available credits, and spent credits as equivalent.

## 14. Efficient figure and page design

The supplementary material has no strict page limit, but we still want a clear and efficient presentation.

Use a consistent academic visual style.

Prefer:

- White backgrounds.
- Thin dark-gray lines.
- A restrained blue accent.
- Orange for speculative or otherwise clearly defined commitment-related actions.
- Gray dashed outlines for planned but unexecuted actions.
- Consistent fonts.
- Readable labels.
- Simple arrows.
- Compact captions.
- Consistent action identifiers.
- High-quality original images.

Avoid:

- Decorative infographic styles.
- Large title banners.
- Excessive colors.
- Gradients and shadows.
- Promotional visual design.
- Oversized legends.
- Tiny text.
- Extremely dense tool transcripts.

### 14.1 Full visual case-study layout

For the strongest examples, consider using a full-width figure containing:

Top row:

- Original image or images.
- Benchmark question.
- Budget and deadline.
- Conditional investigation graph.

Middle row:

- Key intermediate visual evidence.
- Grounding overlays.
- Selected crop regions.
- Actual zoomed images.
- OCR or depth outputs.

Bottom row:

- Matched scheduling timelines.
- Relevant observation and commitment events.
- Small outcome comparison.
- Final answer and evidence status.

Use a layout that allows the reader to connect the same action across the conditional graph, visual artifacts, and scheduling timeline.

### 14.2 Focused mechanism figures

Some examples do not require a complete agent trajectory.

For example:

- An elastic translation case may be best explained through a root-versus-edited schedule and two intermediate visual artifacts.
- A commitment-timing case may require only the initial observation, optional tool action, and matched budget comparison.
- A resource-contention case may need a small conditional graph and a resource-oriented timeline.
- An overrun case may need only a short event sequence and recovery outcome.

Choose the representation according to the scientific question.

Do not force every example into an identical figure format if that makes the presentation inefficient.

### 14.3 Complete trajectory versus partial trajectory

For at least one or two of the strongest examples, show the complete meaningful cycle from the input question to the final agent answer.

For other cases, show only the portion of execution relevant to the methodological finding, together with sufficient context to understand it.

You may omit:

- Repeated system prompts.
- Irrelevant memory updates.
- Long JSON payloads.
- Unnecessary token statistics.
- Repeated agent messages.
- Large numerical arrays.
- Tool outputs unrelated to the demonstrated mechanism.

Clearly indicate when a trajectory is abbreviated.

Do not omit an event that is necessary to explain the scheduling decision, account for expenditure, or understand the final outcome.

### 14.4 Compact event tables

Where a timeline cannot easily represent a complex decision sequence, use a small event table.

For example:

| Event | Action or observation | Scheduler decision | Committed credits |
|---|---|---|---|
| \(t_1\) | Probe dispatched | Observe | ... |
| \(t_2\) | Probe completed | Resolve guard | ... |
| \(t_3\) | Optional action removed | Avoid commitment | ... |
| \(t_4\) | Required evidence ready | Terminate investigation | ... |

This table is only a structural example.

Populate it with real execution events and verified values.

Do not use a large table when a clear visual timeline would be more informative.

## 15. Use existing experimental records before performing new executions

The final scientific campaign is already completed.

First attempt to construct the qualitative examples from the frozen experimental evidence and original execution records.

Prefer:

1. Recovering complete original trajectories.
2. Recovering original tool artifacts.
3. Rendering figures from existing structured outputs.
4. Deterministically reconstructing exact image crops or overlays.
5. Replaying existing scheduling records.
6. Performing limited additional qualitative executions only when necessary.

Do not rerun the full experimental campaign.

Do not regenerate the entire agent-plan population.

Do not perform new hyperparameter optimization.

Do not change the method to produce more visually attractive qualitative examples.

Do not search for favorable seeds by repeatedly executing a case until the desired outcome appears.

Existing scientific findings must remain frozen.

## 16. Additional qualitative executions, if necessary

You are authorized to perform limited, targeted executions if required to recover missing visual artifacts, obtain complete visible agent trajectories, or illustrate an important mechanism that cannot be presented adequately from the existing records.

Before running additional executions:

- Identify the specific scientific purpose.
- Identify the missing evidence.
- Determine whether a reconstruction or deterministic replay would suffice.
- Record the benchmark item.
- Record the intended comparison methods.
- Record the plan source.
- Record the operating point.
- Record the expected resource requirements.
- Record the intended stopping condition.

Keep the execution scope small.

Use the final BICAS-VL implementation and the existing benchmark and tool infrastructure.

Preserve the established model, tools, prompts, scheduler settings, and accounting rules when reproducing an existing experiment.

If you run a new illustrative configuration, disclose any differences from the frozen campaign.

If an existing frozen investigation is re-executed, distinguish its new timing measurements from the original measurements.

Physical execution times can vary. Do not combine tool artifacts from a new execution with historical timing records while presenting them as one identical trajectory.

If a benchmark-grounded modeled case is newly constructed to illustrate the method, label it clearly as a new illustrative modeled case.

Do not treat these additional qualitative examples as confirmatory evidence.

Do not add their results to the original 1,280 native configurations, hypothesis tests, confidence intervals, or other frozen aggregate outcomes.

Store new qualitative execution records in a separate output directory.

For example:

`/home/ai5377/BITE-harness/outputs/b9-final-icaps-campaign/qualitative_cases/`

Use a new clearly identified output namespace and ensure that the existing campaign analyses do not inadvertently include it.

Do not overwrite any original evidence.

If GPU execution is unavailable or unauthorized, complete the strongest available qualitative examples from archived evidence and clearly document which additional cases could not be executed.

## 17. Capture all necessary visual and scheduling evidence

If new executions are required, ensure that the relevant trace and artifact capture is enabled before launching them.

For each selected execution, preserve where available:

- Original image files.
- Image identifiers.
- Exact user question.
- Ground-truth answer.
- Agent-generated plan.
- Visible agent messages.
- Tool-call arguments.
- Parent image handles.
- Crop coordinates.
- Intermediate image artifacts.
- Tool output payloads.
- Observation outcomes.
- Action identifiers.
- Scheduling decisions.
- Resource usage.
- Budget-accounting events.
- Dispatch timestamps.
- Completion timestamps.
- Evidence-adoption timestamps.
- Candidate and accepted schedules.
- Verification results.
- Recovery events.
- Final evidence and answer.
- Scoring outcome.

Use existing logging and export infrastructure wherever possible.

If additional instrumentation is required, keep it isolated and nonintrusive.

Do not modify BICAS-VL's scheduling decisions, experimental behavior, or frozen implementation.

Check whether instrumentation can affect latency.

If so, report the resulting timing measurements as instrumented qualitative executions rather than equivalent frozen performance measurements.

## 18. Maintain scientific provenance

For every figure, table, and qualitative claim, maintain a machine-readable provenance manifest.

The manifest should identify:

- Case identifier.
- Benchmark.
- Question identifier.
- Experimental population.
- Plan source.
- Operating point.
- Method.
- Source revision.
- Execution identifier.
- Original evidence path.
- Tool artifact paths.
- Source timestamps.
- Relevant verification receipts.
- Budget and deadline.
- Whether the case is archived or newly executed.
- Whether scheduling evidence is physical or modeled.
- Whether images are original outputs or reconstructed visualizations.
- Any data transformations used in figure generation.
- The corresponding manuscript subsection and figure label.

Preserve full provenance privately.

Do not expose identifying usernames, cluster paths, GPU identifiers, private URLs, or other author-identifying information in the submitted paper.

Where necessary, use anonymous case identifiers in the manuscript.

The private manifest should allow the authors to trace every qualitative result back to its source.

## 19. Generate publication-quality figures reproducibly

Use programmatic figure-generation tools where possible.

Suitable options include:

- Matplotlib.
- Pillow for image preparation.
- OpenCV for verified image-coordinate transformations.
- SVG.
- TikZ.
- Other reproducible vector drawing tools already available in the repository.

Prefer vector PDFs for diagrams, action graphs, timelines, labels, and tables.

Embedded benchmark photographs and tool-generated images may remain raster elements.

Text and mathematical labels should remain selectable where possible.

Do not use generative image synthesis to recreate benchmark inputs, crops, grounding outputs, depth maps, or other experimental evidence.

The visualizations must represent actual data.

Store the final figures under:

`/home/ai5377/BITE-harness/icaps_27/Figures/`

Use clear filenames such as:

- `qualitative_grounding_commitment.pdf`
- `qualitative_zoom_ocr.pdf`
- `qualitative_deadline_speculation.pdf`
- `qualitative_resource_contention.pdf`
- `qualitative_elastic_execution.pdf`
- `qualitative_agent_generated_plan.pdf`
- `qualitative_recovery.pdf`

These are suggested names, not mandatory filenames.

Organize the actual figure collection according to the cases selected.

Preserve the figure-generation scripts and corresponding case manifests in an appropriate reproducibility directory.

Do not include unnecessary intermediate files in the manuscript figure directory.

Inspect all generated figures visually.

Verify that images are not distorted, labels are readable, crop coordinates are correct, mathematical symbols render properly, and timelines match the recorded values.

## 20. Write the supplementary qualitative results in LaTeX

Create:

`/home/ai5377/BITE-harness/icaps_27/Sections/qualitative_result.tex`

Use a section title such as:

```latex
\section{Qualitative Analysis of Agentic Execution}
\label{sec:qualitative_results}
```

Follow the existing manuscript's supplementary section hierarchy and numbering conventions.

Inspect the current main document before choosing the exact sectioning commands.

A suitable structure is:

```latex
\section{Qualitative Analysis of Agentic Execution}
\label{sec:qualitative_results}

% Brief description of case selection and evidence types.

\subsection{Observation-Dependent Acquisition}

% Grounding, counting, or inspection cases.

\subsection{Commitment Timing and Deadline Protection}

% Delayed commitment and necessary speculation.

\subsection{Resource-Conditioned Scheduling}

% Resource contention and information availability.

\subsection{Information-Protected Elastic Execution}

% Matched root and runtime schedules.

\subsection{Agent-Generated Conditional Plans}

% Complete practical agentic execution.

\subsection{Recovery and Applicability}

% Relevant limitations and no-improvement cases.
```

This is a proposed structure.

Adapt it based on the actual case selection.

Do not create empty subsections or repetitive examples merely to satisfy this structure.

Begin with a brief explanation of the qualitative evaluation purpose and case-selection procedure.

A suitable writing direction is:

"These examples illustrate how scheduling decisions affect visual evidence acquisition. We select investigations that expose different aspects of the methodology, including observation-dependent commitment, deadline-driven speculation, and elastic execution. We distinguish benchmark-grounded plans, plans generated through targeted agent elicitation, and autonomous trajectories."

Write the actual introduction based on the selected records.

For each principal case:

- Introduce the visual question.
- Explain the specific scheduling difficulty.
- Show the conditional investigation plan.
- Present the relevant execution and intermediate evidence.
- Compare the scheduling decisions.
- Explain the observed outcome.

Use cross-references to the existing Problem Statement, Methodology, and theoretical justification where useful.

Do not repeat full mathematical derivations.

The qualitative section should make those concepts easier to understand through concrete examples.

## 21. Writing style

Use simple, standard academic English.

The writing should be natural, precise, and easy to follow.

Make each example read like a scientific story:

The agent receives a difficult visual question. It declares or follows an investigation plan. An observation is needed before a later acquisition can be selected. Waiting and early commitment create different consequences. BICAS-VL schedules the investigation according to its information, resource, budget, and deadline constraints. The resulting evidence is returned to the agent.

Then explain the actual observed outcome.

Avoid generic descriptions such as:

- "This example demonstrates the robustness of our framework."
- "The proposed methodology significantly enhances agent performance."
- "The framework effectively solves complex visual tasks."
- "The results highlight the superiority of the proposed approach."

Instead, describe precisely what happened.

For example, a useful writing pattern would be:

"The initial grounding result determines whether focused inspection is needed. Dynamic speculation launches the additional acquisition before that result is available. BICAS-VL retains the acquisition as a pending action, allowing the observation to remove it from the remaining schedule."

This is an illustrative writing pattern, not an experimental claim. Use it only where the records support the described behavior.

When the figure already shows the exact timing and expenditure values, explain the scientific significance rather than listing every number again.

Do not write lengthy standalone descriptions of familiar visual tools.

Do not reproduce raw logs when a short explanation and a figure communicate the same information.

Use a connected narrative in which each case introduces a different aspect of the original research problem.

## 22. Align every qualitative example with the current scientific claims

The latest manuscript reports the following principal quantitative findings:

- Acquisition expenditure reductions of 13.8% and 13.3% against Dynamic speculation on the development and held-out populations.
- Failure-aware latency noninferiority relative to Ready-action at a 0.5 s margin.
- 72 and 68 fewer unnecessary credits in the matched EarlyCommit comparison.
- A 73% median paired investigation-level failure-aware latency reduction against Protected verified execution.
- 252 of 252 joint successes at the tested modeled duration levels within the declared envelope.
- Mathematical validation of acquisition and deadline–charge deductions.
- Successful execution of eligible agent-generated conditional plans.
- Limited natural autonomous activation.

Use the qualitative examples to explain the mechanisms behind these results.

Do not present the selected examples as independent confirmation of the aggregate effect sizes.

Verify every value against the authoritative records.

Maintain the existing scientific boundaries:

- No general global optimality claim.
- No general finite-capacity exactness claim.
- No unconditional physical deadline guarantee.
- No established autonomous-agent speedup or accuracy improvement.
- No demonstrated structural runtime superiority over VTO-Elastic on the tested populations.
- No assumption that every investigation benefits from elastic execution.
- No assumption that every agent declares a suitable conditional plan.

The examples should strengthen the reader's understanding of what the completed research establishes.

## 23. Distinguish evidence-ready latency from final-answer latency

Pay particular attention to this distinction throughout the qualitative section.

Our methodology primarily schedules the acquisition of evidence.

Evidence-ready latency concerns the time at which the required evidence has been legally acquired and adopted according to the experimental definition.

Answer-ready latency additionally includes the agent's subsequent reasoning and answer generation.

Do not interpret a reduction in evidence-ready time as an identical reduction in complete agent response time.

When both values are available, report them separately.

If the final answer is missing from an archived scheduling record, do not invent one.

If a complete answer is obtained through an additional execution, identify that execution separately.

The visual question-answering outcome is useful context, but the principal scientific comparison remains the acquisition scheduling behavior.

## 24. Integrate the qualitative section into the existing supplement

After writing the new section, inspect:

`/home/ai5377/BITE-harness/icaps_27/AnonymousSubmission2027.tex`

Include `Sections/qualitative_result.tex` in the existing supplementary material at an appropriate location.

Prefer placing it after the supplementary quantitative results so that reviewers can first examine the numerical evidence and then inspect the qualitative mechanisms.

Preserve the existing theoretical justification, supplementary experimental results, section labels, bibliography, and official style settings.

Make only the minimum integration change necessary to include the new section.

Do not rewrite the abstract, introduction, problem statement, methodology, Results and Discussion, or conclusion as part of this task.

Do not modify the existing methodology overview figure.

Do not move qualitative figures into the four-page main paper.

If a particular qualitative example would be especially valuable in the main paper, identify it separately in the author report. I will decide whether to include it later.

## 25. Compile and visually inspect the supplementary results

Compile the complete manuscript using the existing LaTeX build workflow.

Prefer pdfLaTeX and the official AAAI 2027 template.

Ensure that:

- All new figures are included.
- All references resolve.
- Figures and captions fit the intended page widths.
- Mathematical labels render properly.
- Original and cropped images remain readable.
- Scheduling timelines are legible.
- No figure extends beyond the margins.
- No unnecessary blank pages are introduced.
- Supplementary appendix numbering remains correct.
- Existing main-paper content remains unchanged.

Inspect the actual rendered qualitative pages.

Do not rely solely on successful LaTeX compilation.

If official pdfLaTeX is unavailable, use the existing approximate preview workflow if suitable and report that limitation.

Do not modify the official style file to accommodate the qualitative section.

## 26. Required work sequence

Carry out the task in the following order.

**Phase 1: Research understanding.** Read the complete current manuscript and understand its agentic motivation, methodology, theory, and quantitative results.

**Phase 2: Presentation reference.** Study Figure 3 and Appendix F of OpenVLHarness.

**Phase 3: Evidence discovery.** Inspect the final experiments, available trajectories, plans, visual artifacts, scheduling records, and verification receipts.

**Phase 4: Candidate selection.** Construct the qualitative case inventory and identify the most complementary and informative examples.

**Phase 5: Evidence recovery.** Recover original artifacts and reconstruct exact visualizations from existing records.

**Phase 6: Limited additional execution.** Perform targeted qualitative runs only when genuinely necessary and within available execution permissions.

**Phase 7: Figure generation.** Produce scientifically accurate diagrams, intermediate evidence panels, scheduling timelines, and compact comparisons.

**Phase 8: Scientific writing.** Write `qualitative_result.tex` using a natural, connected scientific narrative.

**Phase 9: Integration and compilation.** Include the section in the existing supplement and inspect the rendered pages.

**Phase 10: Verification.** Verify each qualitative claim, displayed artifact, scheduling event, numerical measurement, and figure against its source.

Do not stop after proposing possible examples.

Perform the actual evidence analysis, figure generation, manuscript writing, and available verification.

## 27. Final deliverables

Provide the following deliverables.

### A. LaTeX qualitative results

`/home/ai5377/BITE-harness/icaps_27/Sections/qualitative_result.tex`

This must contain the completed qualitative analysis, not a placeholder or a proposed outline.

### B. Publication figures

All final qualitative figures stored in:

`/home/ai5377/BITE-harness/icaps_27/Figures/`

Include actual benchmark images and actual tool-generated visual evidence where relevant.

### C. Reproducible figure-generation sources

Preserve the scripts and data required to regenerate the qualitative figures.

### D. Qualitative evidence manifest

Provide a machine-readable record linking all cases and claims to their original or newly collected evidence.

### E. Private author report

Provide a concise report summarizing:

- Which cases were investigated.
- Which cases were selected.
- Why each selected case is scientifically useful.
- Which datasets are represented.
- Which methodological components are demonstrated.
- Which cases use template-generated plans.
- Which cases use agent-generated plans.
- Which cases use autonomous trajectories.
- Which cases use modeled replay.
- Which visual artifacts were recovered or reconstructed.
- Whether additional physical executions were necessary.
- Which configurations were executed.
- Any instrumentation or protocol differences.
- Any observed failure or limitation.
- The number of qualitative pages and figures.
- Compilation status.
- All modified or created files.

For every additional execution, explicitly state that it is a separate qualitative demonstration and was not included in the frozen quantitative results.

Also identify the strongest one or two examples that could potentially be included in the main paper if the authors later decide to allocate space.

## 28. Strict scientific and repository restrictions

Do not modify the final BICAS-VL algorithm.

Do not develop a new B10 variant.

Do not modify the mathematical theory.

Do not change the frozen experimental populations or statistics.

Do not alter previous execution records.

Do not replace unsuccessful examples with invented successful outcomes.

Do not fabricate tool calls, observation outputs, images, crops, agent reasoning, timestamps, verification receipts, or final answers.

Do not describe a modeled trajectory as a real physical execution.

Do not describe a template-generated plan as an autonomous agent-generated plan.

Do not imply that targeted elicitation demonstrates natural autonomous planning.

Do not silently combine evidence from unrelated executions.

Do not change existing main-paper sections.

Do not modify the existing methodology overview figure.

Do not commit or push changes without author approval.

Remember that `icaps_27` is a separately cloned manuscript repository inside BITE-harness.

Preserve all existing author changes and frozen research artifacts.

## 29. Final quality standard

After reading the qualitative section, a reviewer should clearly understand:

- Why the original visual question requires an agent to acquire external evidence.
- Why some acquisitions depend on observations.
- Why their execution timing matters.
- Why simply waiting or speculating is insufficient in certain circumstances.
- How BICAS-VL chooses and protects commitment timing.
- How the scheduler operates under budget, deadline, dependency, and resource constraints.
- How elastic execution removes unnecessary waiting.
- How the acquired visual evidence is returned to the agent.
- What practical benefits the method provides.
- Under which conditions those benefits are limited.

The qualitative results must connect the paper's abstract, introduction, mathematical problem formulation, methodology, and quantitative findings to concrete agentic AI executions.

Show the research problem through actual visual tasks.

Show the methodology through actual scheduling decisions.

Show the practical consequences through actual evidence, acquisition expenditure, completion times, and agent outcomes.

Use the strongest scientifically supported examples, present them naturally, and avoid unnecessary material.

Complete the actual qualitative section and its figures, verify their scientific accuracy, and provide the final author report.
