
# Task: Conservative Language Editing and Natural Academic Writing Review of BICAS-VL

## 1. Project location

The LaTeX paper is located at:

`/home/ai5377/BITE-harness/icaps_27`

Paper title:

**BICAS-VL: Budgeted Information-Aware Conditional Action Scheduling for Vision-Language Agents**

The main manuscript and supplementary material are organized into different LaTeX files.

Your task is to directly modify the relevant LaTeX source files to improve the naturalness of the paper's writing.

This is strictly a language-editing task. It is not a scientific revision, methodological improvement, mathematical review, or experimental revision.

The objective is to make the paper read like a researcher wrote it using simple, clear academic English.

## 2. Strict editing requirements

Follow these requirements throughout the task:

1. Only change language that is clearly unnatural, artificial, unnecessarily complicated, mechanically structured, or awkward.

2. Preserve the exact meaning of every modified sentence.

3. Use simple English, approximately IELTS 6–6.5 level for ordinary explanatory prose, while retaining necessary scientific terminology.

4. Prefer short and direct sentences where possible.

5. Do not introduce new scientific claims, interpretations, explanations, assumptions, motivations, or conclusions.

6. Do not strengthen or weaken any existing claim.

7. Do not rewrite an entire paragraph when changing one sentence or phrase is sufficient.

8. Do not modify a sentence that already sounds natural.

9. If you are uncertain whether a replacement preserves the original meaning, retain the original sentence.

10. Do not introduce artificial grammatical mistakes, informal expressions, or unusual sentence structures to imitate human writing.

11. Avoid replacing simple vocabulary with sophisticated synonyms.

12. Avoid adding em dashes, promotional language, unnecessary transitions, or generic academic filler.

13. Preserve the paper's existing academic tone.

14. Do not optimize for an AI detector score. Improve readability and naturalness through genuine language editing.

15. Keep the main manuscript approximately the same length. Prefer replacements that are equal in length or shorter, provided that the meaning remains unchanged.

## 3. Protected scientific content

The following must remain unchanged:

- All mathematical equations and symbols.
- Mathematical definitions.
- Theorem, proposition, lemma, and corollary statements.
- Proof assumptions and logical arguments.
- Strict and non-strict inequalities.
- Algorithmic conditions.
- Mathematical quantifiers.
- Experimental values and numerical results.
- Statistical tests, confidence intervals, significance levels, and p-values.
- Hypotheses H1, H2, and H3.
- Dataset names.
- Model names.
- Method and baseline names.
- Citations and bibliography entries.
- Equation, figure, table, and section references.
- Figure graphics and table data.
- Experimental protocols.
- Limitations and negative findings.
- Anonymization and submission information.
- LaTeX formatting commands and conference template requirements.

Do not remove limitations to improve readability.

In particular, preserve the distinctions between:

- Necessary and sufficient conditions.
- Modeled and physical execution.
- Evidence-ready and answer-ready latency.
- Expected expenditure and hard acquisition budget.
- Required and speculative acquisitions.
- Root schedule and verified continuation.
- Development and held-out populations.
- Investigation-level and configuration-level statistics.
- Joint scheduling success and answer correctness.
- Conditional guarantees and unconditional guarantees.
- Delayed commitment and elastic execution.
- Mathematical validation and practical applicability.
- Targeted plan elicitation and autonomous agent trajectories.
- An action being required by a scenario and an action being necessarily acquired by a feasible policy.

These distinctions are central to the scientific contribution.

## 4. Technical terms that should not be simplified unnecessarily

Keep established terminology, including:

- Nonanticipativity
- Observation backbone
- Information-aware acquisition
- Information lead
- Information protection
- Conditional investigation plan
- Irreversible acquisition expenditure
- Conservative duration envelope
- Resource-conditioned acquisition
- Verified conditional scheduling
- Pathwise budget reservation
- Evidence-ready latency
- Failure-aware loss
- Verified root witness
- Elastic execution
- Suffix translation
- Mandatory-action advancement
- Scenario-wise constraints
- Budget-protected recovery
- Exact-reference validation
- Noninferiority
- Deadline–charge bounds
- Split-conformal calibration

The surrounding prose may be simplified. The technical terms themselves are not evidence of artificial writing.

## 5. Repository inspection

Before modifying anything:

- Inspect the repository structure.
- Identify the main LaTeX entry point.
- Follow all `\input` and `\include` commands.
- Locate the actual files containing each section and appendix.
- Inspect the existing Git status.
- Preserve all unrelated user modifications.
- Identify the existing compilation command.
- Read the current manuscript before applying the replacements below.

The page numbers in this prompt refer to the reviewed 35-page PDF. They may differ from the current compiled version.

Use section titles and original text anchors to locate passages instead of relying on PDF page numbers or assuming source filenames.

Some source sentences may contain LaTeX commands, citations, mathematical notation, or different line breaks. Match their meaning and surrounding context rather than performing blind string replacements.

The following is a targeted list of writing improvements identified during an independent review.

Apply a suggestion only if the corresponding original passage still exists and the replacement preserves its meaning in the current source.

# PART I: MAIN MANUSCRIPT

## 6. Abstract — PDF page 1

The abstract contains several template-like and overly compressed expressions. Make local changes rather than rewriting it completely.

### A1. Opening sentence

Original:

“AI agents increasingly solve complex visual tasks through external tool calls under limited time, computational resources, and budgets.”

Suggested replacement:

“AI agents increasingly use external tools to solve complex visual tasks with limited time, computing resources, and budgets.”

Reason: The original sentence is slightly mechanical. The replacement uses a more natural sentence structure.

### A2. Problem statement

Original:

“Waiting for information risks missing deadlines, while unnecessary speculation wastes acquisition budgets.”

Suggested replacement:

“Waiting for information can lead to missed deadlines, while unnecessary speculation wastes acquisition budgets.”

Reason: A more natural expression of the same trade-off.

### A3. Generic transition

Original:

“To address this problem, we propose BICAS-VL, a budgeted information-aware conditional action scheduling framework for vision-language agents.”

Suggested replacement:

“We propose BICAS-VL, a budgeted information-aware conditional action scheduling framework for vision-language agents.”

Reason: The preceding sentences already explain the problem. The introductory phrase is unnecessary.

This is a low-priority change, not a mandatory rule against using the phrase elsewhere.

### A4. Method description

Original:

“Our methodology identifies necessary early acquisitions, derives latest permissible action-start times, and adapts verified schedules to early tool completions.”

Suggested replacement:

“Our method identifies which acquisitions must start early, determines the latest times at which actions can start, and adjusts verified schedules when tools finish early.”

Reason: The original contains unnecessarily dense expressions, particularly “latest permissible action-start times.”

### A5. Experimental comparison

Original anchor:

“reduces acquisition expenditure by 13.8% and 13.3% against dynamic speculative scheduling”

Suggested replacement:

“reduces acquisition expenditure by 13.8% and 13.3% compared with dynamic speculative scheduling”

Keep the remaining sentence, population descriptions, and percentages unchanged.

### A6. Agent-generated plans

Original:

“Targeted plan elicitation yields 13 eligible agent-generated plans.”

Suggested replacement:

“Targeted prompting produces 13 eligible agent-generated plans.”

Reason: Simpler wording without changing the experiment.

### A7. Autonomous applicability

Original:

“In fully autonomous trajectories, BICAS-VL activates once in 64 questions, leaving its end-to-end effect undetermined.”

Suggested replacement:

“In fully autonomous trajectories, BICAS-VL activates for only one of the 64 questions. Its end-to-end effect remains unclear.”

Reason: The original ending is mechanically compressed. Preserve the limited applicability finding.

Do not change this into a positive end-to-end effectiveness claim.

## 7. Section 1: Introduction — PDF pages 1–2

### I1. Opening sentence

Original:

“AI agents use external tools to acquire evidence beyond their internal knowledge.”

Suggested replacement:

“AI agents use external tools to obtain evidence that is not available from their internal knowledge.”

Reason: More natural wording of the motivation.

### I2. Dense problem description

Original:

“With irreversible tool costs, a hard acquisition budget, and an evidence deadline, agents must decide not only which tools to use, but when.”

Suggested replacement:

“When tool costs are irreversible and agents face a hard acquisition budget and an evidence deadline, they must decide which tools to use and when to use them.”

Reason: The original compresses several conditions into one introductory phrase.

### I3. Awkward experimental expression

Original anchor:

“at the modeled duration envelope”

Suggested replacement:

“under the modeled duration envelope”

Apply this only to the introductory example involving the 174 of 252 joint successes.

Keep the result and its modeled nature unchanged.

### I4. Prediction-based speculation

Original:

“Predictive speculation trades cost for latency, but discarding unused results cannot recover spent credits.”

Suggested replacement:

“Predictive speculation can reduce latency at additional cost, but discarding unused results does not recover the credits already spent.”

Preserve the associated citation in its original logical location.

Reason: The replacement makes the trade-off easier to understand without changing the claim.

### I5. Research focus

Original:

“Our focus is on necessary early acquisitions under hard budgets and deadlines, and eliminating idle time without weakening that protection.”

Suggested replacement:

“We study which acquisitions must start early under hard budgets and deadlines, and how to reduce idle time without weakening this protection.”

Reason: More direct explanation of the research focus.

### I6. Budget reservation

Original:

“BICAS-VL seeks verified schedules that favor waiting when feasible and reserves budget for remaining obligations.”

Suggested replacement:

“BICAS-VL searches for verified schedules that allow waiting when feasible and reserves enough budget for the remaining obligations.”

Reason: Slightly more natural and explicit.

### I7. Dense description of elastic execution

Original:

“Independently verified elastic edits exploit early tool completions without advancing unresolved speculative commitments relative to their informing probes.”

Suggested replacement:

“Independently verified elastic edits make use of early tool completions without moving unresolved speculative commitments earlier relative to the probes that inform them.”

Reason: The original is difficult to read because of the compressed phrase “their informing probes.”

Do not remove the relative-timing requirement.

### I8. Experimental summary

Original anchor:

“On development, elastic execution achieves”

Suggested replacement:

“On the development population, elastic execution achieves”

Reason: “On development” sounds like internal experimental shorthand rather than natural manuscript prose.

### I9. Closing experimental summary

Original:

“Elicitation yields 13 eligible agent-generated plans; one activation across 64 autonomous questions leaves end-to-end effects undetermined.”

Suggested replacement:

“Targeted prompting yields 13 eligible agent-generated plans. BICAS-VL activates for only one of the 64 autonomous questions, so its end-to-end effects remain unclear.”

Reason: The original combines separate experimental findings into an unnecessarily compressed sentence.

### I10. Contributions

The contribution list is generally acceptable.

Do not rewrite the contributions to make them sound more impressive. Preserve the exact distinction between:

- Exact characterization under ample capacity.
- Certified bounds under limited capacity.
- Verified conditional scheduling.
- Real-tool evaluation and autonomous integration assessment.

Only fix a clearly awkward grammatical expression if one remains after applying the preceding edits.

## 8. Section 2: Problem Statement — PDF page 2

This section is mostly natural technical writing.

Do not rewrite it.

The definitions of actions, scenarios, costs, observable history, required-action completion, evidence termination, optimization objectives, and feasibility constraints must remain unchanged.

The mathematical density is appropriate for this section and should not be treated as artificial writing.

## 9. Section 3: Methodology — PDF pages 2–3

### M1. Section opening

Original:

“BICAS-VL derives which acquisitions are necessary, searches for a verified conditional schedule, and updates it as evidence arrives.”

Suggested replacement:

“BICAS-VL determines which acquisitions are necessary, searches for a verified conditional schedule, and updates the schedule as evidence arrives.”

Reason: “Derives which acquisitions” is an awkward combination of words.

### M2. Section 3.1: Limited-capacity explanation

Original:

“The ample-capacity characterizations then give necessary conditions that resource-conditioned information-separation deductions can strengthen.”

Suggested replacement:

“The ample-capacity characterizations still provide necessary conditions. Resource-conditioned information-separation deductions can strengthen these conditions.”

Reason: The original contains several technical concepts compressed into one sentence.

Retain the established technical terminology.

### M3. Section 3.2: Speculative candidate search

Original anchor:

“It first seeks a non-speculative schedule, then uses bounded policy search and structural timing deductions to consider speculative schedules if none is found.”

Suggested replacement:

“It first searches for a non-speculative schedule. If none is found, it uses bounded policy search and structural timing deductions to consider speculative schedules.”

Reason: The conditional search process is easier to follow in two sentences.

Do not imply that failing to find a schedule proves infeasibility.

### M4. Section 3.2: Waiting for information

Original:

“Waiting to commit lets observations rule out unnecessary purchases.”

Suggested replacement:

“Delaying commitment allows observations to rule out unnecessary acquisitions.”

Reason: “Purchases” is less consistent with the technical language of the paper.

### M5. Section 3.3: Verifier explanation

Original:

“The verifier also checks immutable history, information protection, and candidate validity at adoption.”

Suggested replacement:

“The verifier also checks that the execution history remains unchanged, information protection is preserved, and the candidate is still valid when adopted.”

Reason: The original is overly compressed and dominated by abstract nouns.

Preserve all three verification checks.

### M6. Section 3.3: Dispatch lateness

Original:

“After a history change, re-certifying the incumbent can absorb dispatch lateness within the remaining certified deadline.”

Suggested replacement:

“After a change in the observed history, re-certifying the current schedule can accommodate dispatch delays within the remaining certified deadline.”

Reason: “Absorb dispatch lateness” is unnecessarily artificial wording.

The replacement must not suggest that every delay can be accommodated.

### M7. Section 3.3: Agent interaction

Original:

“Agents select tools and declare plans. BICAS-VL schedules them using shared resource pools and budget accounting, then returns the evidence to the agents for reasoning and answer generation.”

Suggested replacement:

“Agents select tools and declare plans. BICAS-VL schedules the actions using shared resource pools and budget accounting. It then returns the evidence to the agents for reasoning and answer generation.”

Reason: Clearer reference to what is being scheduled.

### M8. Figure 1

The figure caption is mostly technical and should remain unchanged.

Do not change the figure, symbols, example, numbered steps, or guarantee conditions merely to improve writing style.

## 10. Section 4: Results and Discussion — PDF pages 3–4

This section is a high priority because several expressions read like compressed experimental notes.

### R1. Experimental setup

Original:

“We execute conditional plans grounded in eight visual benchmarks with real tools.”

Suggested replacement:

“We use real tools to execute conditional plans based on eight visual benchmarks.”

Reason: More natural word order.

### R2. Acquisition expenditure

Original:

“Committed credits cover every dispatch, including retries.”

Suggested replacement:

“Credits are charged for every dispatch, including retries.”

Reason: Directly states the accounting rule.

### R3. Expenditure and latency

Original anchor:

“on development and held-out, chiefly by avoiding unnecessary charges, with similar joint success”

Suggested replacement:

“on the development and held-out populations, mainly by avoiding unnecessary charges, with similar joint success”

Keep the percentages and Table 1 reference unchanged.

### R4. Statistical testing

Original:

“Exact sign tests use one paired value per investigation in the frozen H1–H3 sequence.”

Suggested replacement:

“We use one paired value per investigation for the exact sign tests and follow the fixed H1–H3 sequence.”

Preserve the Appendix M reference.

Do not change the statistical procedure or testing order.

### R5. Commitment timing

Original:

“Waiting for observations avoided 72 and 68 unnecessary credits on development and held-out.”

Suggested replacement:

“Waiting for observations avoided 72 and 68 unnecessary credits on the development and held-out populations, respectively.”

Reason: Avoid compressed population names.

### R6. H3 outcomes

Original:

“Every win came from expenditure.”

Suggested replacement:

“Every win resulted from lower unnecessary expenditure.”

Reason: The original is an unnatural shorthand expression. H3 uses unnecessary expenditure on common successes after comparing joint success.

Do not change the H3 ranking procedure.

### R7. Held-out loss

Original:

“The held-out loss was a deadline miss on a no-shift control.”

Suggested replacement:

“The only loss on the held-out population occurred when a deadline was missed on a no-shift control.”

Reason: More natural explanation of the observed result.

### R8. Elastic execution

Original:

“On real development runs, B8 and BICAS-VL started from identical verified witnesses on all 128 plan points.”

Suggested replacement:

“In the physical development runs, B8 and BICAS-VL started from identical verified witnesses at all 128 plan points.”

Reason: Minor improvement in wording.

### R9. Most obvious unnatural sentence in this section

Original:

“In modeled ablations, translation alone recovered most of the waiting, and all three operations together reached 1.93 s mean evidence-ready time.”

Suggested replacement:

“In the modeled ablations, translation alone removed most of the waiting time. Combining all three operations reduced the mean evidence-ready time to 1.93 s.”

Preserve the Figure 2b reference.

Reason: Waiting time is reduced or removed, not recovered. The original sentence is highly compressed.

### R10. Mathematical validation

Original:

“The structural deductions improved none of 96 PSPLIB overlays over the previous best bound and closed none of 57 historical intervals.”

Suggested replacement:

“The structural deductions did not improve the previous best bound on any of the 96 PSPLIB overlays or close any of the 57 historical intervals.”

Preserve the citation and Appendix G reference.

Reason: The replacement retains the negative result but presents it in more natural English.

### R11. Agent-generated plans

Original:

“Targeted prompting yielded 13 eligible conditional plans from 64 questions.”

Suggested replacement:

“Targeted prompting produced 13 eligible conditional plans from 64 questions.”

This is a small vocabulary improvement. Do not change the number of eligible plans or the eligibility criteria.

### R12. Autonomous trajectories

Original:

“End-to-end effects remain undetermined.”

Suggested replacement:

“The end-to-end effects remain unclear.”

Preserve the reference to Appendices P–Q.

## 11. Section 5: Conclusion and Future Work — PDF page 4

The conclusion contains several unnecessarily formal or impersonal expressions.

### C1. Effectiveness conditions

Original:

“Its effectiveness depends on the availability of valid conditional investigation plans and reliable duration estimates.”

Suggested replacement:

“Its effectiveness depends on having valid conditional investigation plans and reliable duration estimates.”

### C2. Deadline protection

Original:

“Deadline protection is conditional on the verification model and its execution assumptions.”

Suggested replacement:

“Deadline protection depends on the verification model and its execution assumptions.”

Reason: Simpler expression of the same conditional guarantee.

### C3. Autonomous limitation

Original:

“Rare activation in autonomous trajectories left the end-to-end effect undetermined.”

Suggested replacement:

“BICAS-VL was rarely activated in autonomous trajectories, so its end-to-end effect remains unclear.”

Reason: The original sounds abstract and mechanically constructed.

### C4. Future work

Original:

“Future work will explore autonomous plan generation and online duration adaptation to extend verified scheduling to more dynamic agentic environments.”

Suggested replacement:

“In future work, we will explore autonomous plan generation and online duration adaptation to apply verified scheduling in more dynamic agentic environments.”

Preserve both future research directions. Do not add new research plans.

# PART II: SUPPLEMENTARY MATERIAL

## 12. Appendix A: Related Work — PDF pages 6–7

This appendix has several conventional LLM-like academic transitions and unnecessarily abstract explanations.

### RW1. Tool-using vision-language agents

Original:

“External tools allow AI agents to acquire information that is unavailable or difficult to infer from their internal knowledge.”

Suggested replacement:

“AI agents can use external tools to obtain information that is unavailable or difficult to infer from their internal knowledge.”

### RW2. Repeated sentence structure

Original anchor:

“through modular multi-agent planning and tool execution, while OpenVLHarness”

The sentence also contains an earlier “while.”

Revise the sentence so that OctoTools and OpenVLHarness are described in separate sentences.

Suggested structure:

“OctoTools extends this approach through modular multi-agent planning and tool execution. OpenVLHarness provides visual tools and persistent multimodal memory for collecting, retaining, and combining evidence across reasoning steps.”

Keep both citations attached to their corresponding methods.

Reason: Repeated use of “while” makes the original sentence awkward.

### RW3. Parallel execution

Original:

“These approaches reduce latency by exploiting execution opportunities before ordinary sequential reasoning would expose them.”

Suggested replacement:

“These approaches reduce latency by starting operations earlier than ordinary sequential reasoning would allow.”

Reason: “Exploiting execution opportunities” and “expose them” are overly abstract.

### RW4. Irreversible expenditure

Original:

“Nevertheless, discarding an unused speculative result does not recover the computational expenditure already incurred.”

Suggested replacement:

“However, discarding an unused speculative result does not recover the computational cost already incurred.”

Reason: Simpler language without changing the observation.

### RW5. Resource-aware planning

Original:

“These methods establish the importance of resource-aware agent decisions, but address objectives different from ours.”

Suggested replacement:

“These methods show the importance of resource-aware decisions, but their objectives differ from ours.”

### RW6. Motivation for budget reservation

Original:

“This distinction motivates our scenario-wise budget reservation and independently verified conditional schedules: an affordable acquisition at the current decision point must not exhaust the budget needed for subsequent required evidence.”

Suggested replacement:

“This motivates our use of scenario-wise budget reservation and independently verified conditional schedules. An acquisition that is affordable now must not exhaust the budget needed to obtain required evidence later.”

Reason: The original is unnecessarily long and formally structured.

### RW7. Conditional planning and scheduling

Original:

“These studies establish important foundations for reasoning about information availability during execution.”

Suggested replacement:

“These studies provide a basis for reasoning about when information becomes available during execution.”

Reason: Replace generic praise-like wording with a direct description.

### RW8. Structural research question

Original:

“BICAS-VL builds on this general connection between information and scheduling, but focuses on a specific structural question: which irreversible acquisitions are forced by an evidence deadline before their necessity can be established?”

Suggested replacement:

“BICAS-VL builds on this connection between information and scheduling. We focus on which irreversible acquisitions must start before their necessity is known in order to meet an evidence deadline.”

Reason: The question is easier to understand without the generic framing.

### RW9. Elastic execution

Original:

“For conditional agent execution, however, advancing an action must account for more than temporal and resource feasibility.”

Suggested replacement:

“In conditional agent execution, advancing an action requires more than checking temporal and resource feasibility.”

### RW10. Final paragraph

Original:

“The resulting execution mechanism connects the structural acquisition reasoning to practical agent behavior: observations are made available as early as possible, uncertain acquisitions are delayed when feasible, and avoidable waiting is removed without invalidating the certified continuation.”

Suggested replacement:

“This allows the structural acquisition reasoning to guide actual agent execution. Observations are made available as early as possible, uncertain acquisitions are delayed when feasible, and avoidable waiting is removed without invalidating the certified continuation.”

Reason: The original opening is abstract and unnecessarily elaborate.

Do not change the three stated properties.

## 13. Appendix B: Theoretical Justification — PDF pages 7–19

This is the most scientifically sensitive part of the paper.

Do not perform extensive paraphrasing here.

Theorems, lemmas, propositions, assumptions A1–A7, conditions E1–E7, equations, proof steps, and mathematical conclusions must remain unchanged.

Only edit the explanatory sentences identified below.

### T1. Appendix B opening

Original:

“This section establishes the theoretical foundations of BICAS-VL and explains why its scheduling decisions address the information-acquisition problem formulated in Section 2.”

Suggested replacement:

“This section presents the theoretical foundations of BICAS-VL and explains how its scheduling decisions address the information-acquisition problem in Section 2.”

Reason: Slight simplification of generic introductory language.

### T2. Appendix B.2 opening

Original:

“The first question is whether the agent can reduce expenditure by observing earlier and committing uncertain acquisitions later, without making its evidence deadline infeasible.”

Suggested replacement:

“We first examine whether the agent can reduce expenditure by observing earlier and delaying uncertain acquisitions while still meeting its evidence deadline.”

Reason: More direct explanation of the theoretical question.

### T3. Appendix B.2, explanation after Theorem B.2

Original:

“This result provides the first justification for prioritizing informative tool calls: under the stated capacity assumptions, earlier mandatory observations can preserve or improve evidence completion without increasing acquisition expenditure.”

Suggested replacement:

“This result explains why informative tool calls can be prioritized. Under the stated capacity assumptions, earlier mandatory observations can preserve or improve evidence completion without increasing acquisition expenditure.”

Preserve the capacity qualification.

### T4. Appendix B.2, explanation after Lemma B.3

Original:

“This distinction defines precisely when speculation becomes unavoidable.”

Suggested replacement:

“This distinction shows when speculation becomes unavoidable.”

This is a small language change. Keep the strict inequality and equality-case discussion unchanged.

### T5. Appendix B.2, discussion after minimum-budget characterization

Original:

“This establishes the underlying trade-off in agentic tool execution: tighter deadlines may require an agent to commit additional acquisition costs before relevant information becomes available.”

Suggested replacement:

“This shows the trade-off in tool execution. Tighter deadlines may require an agent to incur additional acquisition costs before relevant information becomes available.”

Reason: Removes an unnecessarily abstract opening.

### T6. Appendix B.3 opening

Original:

“In practical agentic systems, multiple actions may compete for the same GPU, worker, or tool service.”

Suggested replacement:

“In practice, multiple actions may compete for the same GPU, worker, or tool service.”

### T7. Appendix B.3, resource-induced ordering discussion

Original:

“Resource-order reasoning itself is a standard scheduling technique. Its role here is to determine how shared resources delay the information needed for conditional acquisition decisions.”

Suggested replacement:

“Resource-order reasoning is a standard scheduling technique. Here, we use it to determine how shared resources delay the information needed for conditional acquisition decisions.”

### T8. Appendix B.3, illustrative resource-contention example

Original:

“This example, retained as the W01 mathematical witness in our evaluation, demonstrates that resource contention and information availability cannot always be reasoned about independently.”

Suggested replacement:

“This example, included as the W01 mathematical witness in our evaluation, shows that resource contention and information availability cannot always be analyzed independently.”

Do not modify any quantities or conclusions in the example.

### T9. Appendix B.4, bounded search explanation

Original:

“The bounded search is a procedure for finding verified feasible schedules.”

Suggested replacement:

“The bounded search aims to find verified feasible schedules.”

Keep the next sentence about failure to find a candidate unchanged.

### T10. Appendix B.5 opening

Original:

“Actual tool executions may complete substantially earlier than these durations.”

Suggested replacement:

“Tools may finish much earlier than these modeled durations suggest.”

### T11. Appendix B.5 opening

Original:

“However, advancing every acquisition indiscriminately can destroy the information advantage of delayed commitment.”

Suggested replacement:

“However, moving every acquisition earlier without considering its timing can remove the information advantage of delayed commitment.”

Reason: Avoid unnecessarily dramatic vocabulary such as “destroy.”

### T12. Appendix B.5, residual verification explanation

Original:

“This construction is important because verifying only the unstarted suffix would ignore resources still occupied by running tools.”

Suggested replacement:

“Verifying only the unstarted suffix would ignore resources still occupied by running tools.”

Reason: Remove the generic introductory clause. The technical explanation remains unchanged.

### T13. Appendix B.6 opening

Original:

“The theoretical characterizations explain when acquisitions are necessary. We now isolate the mechanism evaluated by the EarlyCommit experiment: the expenditure difference caused specifically by changing commitment timing.”

Suggested replacement:

“The theoretical characterizations explain when acquisitions are necessary. We now examine how commitment timing affects expenditure, which is the mechanism evaluated in the EarlyCommit experiment.”

Preserve the distinction between acquisition necessity and commitment timing.

### T14. Appendix B.6, explanation after Proposition B.19

Original anchor:

“compressing the observation-to-commitment interval indiscriminately can remove the opportunity to cancel an unnecessary acquisition”

Suggested replacement:

“shortening the observation-to-commitment interval without considering information protection can remove the opportunity to cancel an unnecessary acquisition”

Apply only if the replacement matches the intended meaning in the current paragraph.

### T15. Appendix B.7 opening

Original:

“The theoretical results establish the acquisition structure and the preservation conditions of BICAS-VL. Our empirical evaluation examines whether these properties provide useful improvements in practical agentic tool execution.”

Suggested replacement:

“The theoretical results establish the acquisition structure and preservation conditions of BICAS-VL. Our experiments examine whether these properties lead to improvements in actual tool execution.”

### T16. Appendix B.7, matched EarlyCommit intervention

Original:

“These comparisons provide more direct empirical evidence of the commitment-timing mechanism.”

Suggested replacement:

“These comparisons provide more direct evidence of how commitment timing affects expenditure.”

### T17. Appendix B.7, native campaign description

Original anchor:

“The native qualification, main, and independent campaigns additionally contain 2,424 offline re-certified continuation receipts”

Suggested replacement:

“The qualification, main, and independent physical campaigns also contain 2,424 continuation receipts that were re-certified offline”

Preserve the following statement about integrity violations under the implemented checks.

### T18. Appendix B.7, autonomous evaluation

Original:

“The autonomous evaluation exercised the integration in the multi-agent visual reasoning system.”

Suggested replacement:

“The autonomous evaluation tested the scheduler's integration into the multi-agent visual reasoning system.”

Reason: “Exercised the integration” sounds like an internal software-engineering report.

### T19. Appendix B.7, validation scope

Original anchor:

“checking their computational realization and practical relevance”

Suggested replacement:

“checking how the theoretical results are implemented and how they apply in practice”

Keep the surrounding discussion of exact-reference comparisons, certificate checks, modeled stress experiments, and physical execution audits unchanged.

### T20. Appendix B.7, closing paragraph

Original:

“Together, the theory and evaluation support the central principle of BICAS-VL: costly tool actions should be scheduled according to when their information becomes available, when their commitment becomes necessary, and how verified execution can exploit available timing flexibility.”

Suggested replacement:

“The theory and experiments support the main idea of BICAS-VL. The scheduling of costly tool actions should consider when information becomes available, when commitment becomes necessary, and how verified execution can use the available timing flexibility.”

Reason: Reduce the abstract, polished closing structure without changing the three factors.

### Additional restriction for Appendix B

Do not automatically remove words such as “therefore,” “hence,” “consequently,” or “thus” from mathematical proofs.

These words express logical relationships and are normal in theoretical research.

Only change the specifically identified explanatory prose.

# PART III: SUPPLEMENTARY EXPERIMENTS

## 14. Appendix C: Experimental Design — PDF pages 19–20

### E1. Duration calibration discussion

Original:

“This gap can add protective waiting, which elastic execution can recover.”

Suggested replacement:

“This gap can introduce additional waiting time, which elastic execution can reduce.”

Reason: “Recover waiting” is unnatural.

### E2. Operating points and budgets

Original:

“OP1 therefore tests whether speculation can be afforded at all, and OP2 tests its value when some slack exists.”

Suggested replacement:

“OP1 therefore tests whether the available budget can support speculation, while OP2 tests its value when some budget slack is available.”

Preserve the definitions and equations for OP1 and OP2.

### E3. Agentic population

Original anchor:

“64 further unexposed questions, selected the same way”

Suggested replacement:

“64 additional questions not previously exposed, selected using the same procedure”

Do not change the actual definition of exposure or population separation.

### E4. Experiment roles

Original:

“Table 2 maps each experiment to the methodological claim it tests.”

Suggested replacement:

“Table 2 shows which methodological claim each experiment tests.”

All calibration procedures, resource configurations, population selection rules, and experimental settings should otherwise remain unchanged.

## 15. Appendix D: Evaluation Metrics — PDF page 20

### EM1. Failure-aware loss

Original:

“The frozen analytical penalty ranks a failed configuration behind any success at the same plan point.”

Suggested replacement:

“The predefined penalty ensures that a failed configuration receives a higher loss than any successful run at the same plan point.”

Reason: The original uses unnecessarily abstract wording.

Keep the loss equation, failure penalty, and sensitivity analysis unchanged.

### EM2. Answer accuracy

The answer scorer and handling of failed, empty, and unscorable answers are clearly stated.

Do not modify them.

### EM3. Lower-bound gap closure

Do not change this subsection. The wording defines exact mathematical evaluation criteria.

## 16. Appendix E: Baselines and Ablations — PDF pages 20–21

### BA1. Ready-action comparison

Original:

“Ready-action waits for every guard, exposing deadlines that require speculation.”

Suggested replacement:

“Ready-action waits for every guard to resolve, showing when speculation is needed to meet a deadline.”

### BA2. EarlyCommit comparison

Original:

“EarlyCommit keeps those mechanisms and moves only speculative commitments, isolating timing in H3.”

Suggested replacement:

“EarlyCommit keeps those mechanisms unchanged and moves only speculative commitments. This isolates the effect of commitment timing in H3.”

Do not change the experimental intervention.

## 17. Appendix F: Hyperparameters and Configuration — PDF page 21

The writing is generally direct and sufficiently natural.

Preserve Tables 4–6, parameter values, documented rationales, and missing-information statements.

Do not replace “not documented” with an inferred explanation.

No targeted changes are necessary unless the current source contains an obvious grammatical error.

## 18. Appendix G: Mathematical Validation — PDF pages 21–22

### MV1. Exact reference validation

Original:

“An SMT solver confirmed that no policy lies strictly below any reported expected or robust optimum (636 queries, all UNSAT).”

Suggested replacement:

“An SMT solver confirmed that no policy achieves an objective value strictly below any reported expected or robust optimum (636 queries, all UNSAT).”

Reason: “Policy lies strictly below” is slightly awkward.

### MV2. Scaling limitation

Original:

“Gaps are rare beyond five operations (8 of 112 records); these populations are small and generated, and support no scaling claim.”

Suggested replacement:

“Gaps are rare beyond five operations (8 of 112 records). These populations consist of small generated models and do not support a scaling claim.”

Preserve the negative scaling conclusion.

### MV3. Runtime discussion

Original anchor:

“so the bounds serve as certificates rather than as a speedup”

Suggested replacement:

“so the bounds provide certificates but do not offer a speed advantage on these models”

Keep the exact-search and bounding-pipeline timing results unchanged.

### MV4. External benchmarks

Original anchor:

“The deductions improved none of 96 PSPLIB j30 overlays”

Suggested replacement:

“The deductions did not improve any of the 96 PSPLIB j30 overlays”

Keep the comparison against the strongest earlier bound and the result involving the uncapacitated root unchanged.

### MV5. Gap closure language

Where the prose says that the approach “closed or materially reduced” gaps, retain this terminology because material reduction is explicitly defined.

Do not replace it with “significantly reduced,” which could incorrectly imply statistical significance.

## 19. Appendix H: Modeled Stress Experiments — PDF pages 22–26

This appendix is mainly numerical reporting.

Do not alter:

- Stress coefficients.
- Duration perturbations.
- World-run counts.
- Joint-success counts.
- Budget outcomes.
- Pairwise comparisons.
- Nonanticipativity validation.
- VTO identity checks.

The existing technical language is mostly appropriate.

No broad rewriting is needed.

## 20. Appendix I: Ablation Results — PDF page 26

### AB1. Release-only ablation

Original:

“Release alone removed 26% of B8's mean evidence-ready time under nominal durations.”

Suggested replacement:

“Release alone reduced B8's mean evidence-ready time by 26% under nominal durations.”

Reason: More conventional expression of a relative latency reduction.

### AB2. Translation and advancement

Original:

“Translation and advancement each recovered more waiting”

Suggested replacement:

“Translation and advancement each removed more waiting time”

Keep the Table 9 reference and following result about the envelope unchanged.

### AB3. Commitment timing

Original:

“EarlyCommit isolates commitment timing.”

Suggested replacement:

“EarlyCommit isolates the effect of commitment timing.”

### AB4. Closing reference

Original:

“The native contrast is reported in Appendix K.”

Suggested replacement:

“The corresponding physical execution results are reported in Appendix K.”

Reason: “Native contrast” sounds like experimental pipeline terminology.

## 21. Appendix J: Live Shadow and Native Qualification — PDF page 26

The descriptions of tool stubs, qualification gates, receipt checks, and verification overhead are concise and appropriate.

Do not rewrite the qualification results.

In particular, preserve the distinction between timed tool stubs and physical tool execution.

## 22. Appendix K: Main Development Results — PDF pages 26–28

### MD1. Per-method outcomes

Original:

“Two or three deadline misses per method account for the remaining variation in development joint success.”

Suggested replacement:

“The remaining differences in development joint success arise from two or three deadline misses per method.”

### MD2. Introduction to detailed results

Original anchor:

“Over the 64 development investigations (B8 was absent from the held-out campaign):”

Suggested replacement:

“The comparison covers 64 development investigations because B8 was not included in the held-out campaign.”

Adjust punctuation as necessary to introduce the existing list.

### MD3. Failure-penalty reporting

Original anchor:

“with the same 51/2/11 split”

If the surrounding source clearly identifies the order of these three outcome categories, express the categories explicitly.

For example, use “with the same 51 wins, 2 losses, and 11 ties” only if that ordering is verified from the existing paper or its analysis.

If there is any uncertainty about the categories, leave the original shorthand unchanged.

Do not infer the category ordering.

### MD4. EarlyCommit contrast

Original:

“On the other 64, verified waiting left no speculative commitment to move.”

Suggested replacement:

“On the other 64 plan points, verified waiting meant there were no speculative commitments to move earlier.”

### MD5. Timing violations

Original:

“They are distinct from the witness-status counts”

Suggested replacement:

“These violations are separate from the counts of feasible initial witnesses”

Preserve the associated counts for BICAS-VL and B8.

## 23. Appendix L: Independent Held-Out Confirmation — PDF page 28

### HO1. Opening sentence

Original:

“All 512 frozen real-tool configurations executed exactly once with complete coverage and no integrity violations.”

Suggested replacement:

“All 512 predefined real-tool configurations were executed exactly once, with complete coverage and no integrity violations.”

Reason: More natural grammatical structure.

### HO2. Internal engineering terminology

Original:

“The freeze also listed 1,024 modeled companion cells that were never run.”

Suggested replacement:

“The frozen experimental protocol also listed 1,024 additional modeled configurations that were not executed.”

Reason: “The freeze” and “companion cells” sound like internal project terminology.

Do not remove the fact that these modeled configurations were not executed.

### HO3. Dataset contribution

Original:

“Every dataset contributed savings.”

Suggested replacement:

“BICAS-VL saved credits on every dataset.”

Keep the Figure 4b reference.

## 24. Appendix M: Statistical Evaluation and Robustness — PDF pages 28–29

### ST1. Subheading

Original:

“Why paired, and why investigations.”

Suggested replacement:

“Paired comparisons and investigation-level analysis.”

Reason: The original heading sounds like an informal internal explanation.

### ST2. Failure penalty

Original anchor:

“so unsuccessful runs enter through the frozen penalty”

Suggested replacement:

“so unsuccessful runs are included using the predefined penalty”

Keep the H2 formula and its reference unchanged.

### ST3. Table 12 caption

Original anchor:

“evaluated in the frozen fixed sequence”

Suggested replacement:

“evaluated in the predefined fixed sequence”

Reason: Slightly more conventional academic expression.

### ST4. Description of mean loss

Original:

“The mean of Yj (0.086 and 0.454 s) is driven by a few investigations in which a deadline miss incurs the penalty.”

Suggested replacement:

“A few investigations with deadline-miss penalties account for the mean values of Yj (0.086 and 0.454 s).”

If this replacement appears to overstate the contribution of those investigations, retain the original sentence or use:

“The mean values of Yj (0.086 and 0.454 s) are strongly influenced by a few investigations with deadline-miss penalties.”

Preserve the exact values and notation.

### ST5. Descriptive comparisons

Original:

“The comparison with Dynamic speculation on development investigations was balanced”

Suggested replacement:

“On development investigations, neither BICAS-VL nor Dynamic speculation was consistently faster”

Keep the following counts, p-value, and confidence interval.

Do not modify any statistical formulas or infer additional statistical conclusions.

## 25. Appendix N: Sensitivity and Robustness Analyses — PDF page 29

### SR1. Opening result

Original:

“Savings relative to Dynamic speculation hold at both operating points and across families in both populations.”

Suggested replacement:

“BICAS-VL saves credits relative to Dynamic speculation at both operating points and across families in both populations.”

### SR2. Common-success comparisons

Original:

“Restricting comparisons to common successes leaves BICAS-VL slightly later than Ready-action and Dynamic speculation and substantially earlier than B8.”

Suggested replacement:

“When we compare only runs in which both methods succeed, BICAS-VL reaches evidence slightly later than Ready-action and Dynamic speculation, but substantially earlier than B8.”

Use the evidence-ready endpoint only because this paragraph refers to that metric. Verify the surrounding context before applying.

## 26. Appendix O: Runtime Verification — PDF page 29

### RV1. Duration-envelope violations

Original:

“Runs whose durations left the declared envelope were recorded as explicit violations rather than as verified executions.”

Suggested replacement:

“Runs with durations exceeding the declared envelope were recorded as explicit violations rather than verified executions.”

Reason: Durations exceed a bound or envelope; “durations left the envelope” is awkward.

Preserve the scope of Theorem B.18.

# PART IV: AGENTIC EVALUATION AND QUALITATIVE ANALYSIS

## 27. Appendix P: Agent-Generated Plans — PDF page 30

### AG1. Plan generation

Original:

“Agents were prompted to emit a conditional investigation plan for each of the 64 agentic questions.”

Suggested replacement:

“Agents were prompted to generate a conditional investigation plan for each of the 64 agentic questions.”

### AG2. Plan eligibility

Original:

“The plans fell into these dispositions”

Suggested replacement:

“The plans were classified as follows”

Keep the six categories and all their counts unchanged.

Reason: “Dispositions” is unnecessarily formal here.

### AG3. Feasible improvements

Original:

“Only three offered a jointly feasible improvement.”

Suggested replacement:

“Only three allowed an improvement while satisfying the joint scheduling constraints.”

Confirm that this wording matches the existing meaning of jointly feasible improvement. If there is any ambiguity, leave the original unchanged.

### AG4. Results

Do not change the following findings:

- 13 eligible plans.
- 130 real executions.
- 24 of 26 joint successes for every method.
- 30 versus 36 credits.
- 10 no-improvement controls.
- VTO-Elastic identity across 2,704 comparisons.

These limitations and comparative results must remain intact.

## 28. Appendix Q: Autonomous Agent Trajectories — PDF page 30

### AU1. Deadline scoring

Original:

“Scoring applied the 170 s deadline once the trajectory ended.”

Suggested replacement:

“The scorer checked the 170 s deadline after each trajectory ended.”

### AU2. Scheduler activation

Original:

“The rarity of scheduler activation limits attribution of differences between arms.”

Suggested replacement:

“Because the scheduler was rarely activated, it is difficult to attribute differences between arms to the scheduler.”

Reason: The original is an unnecessarily abstract noun-based sentence.

Keep the following example involving B8 and EarlyCommit and its p-value unchanged.

### AU3. General restriction

Do not rewrite the autonomous evaluation to imply that BICAS-VL improved answer accuracy or end-to-end performance.

The reported activation frequency is insufficient to establish those claims.

## 29. Appendix R: Historical Development Results — PDF pages 30–31

### HD1. Earlier natural-agent pilot

Original:

“This anticipated the low activation reported in Appendix Q.”

Suggested replacement:

“This is consistent with the low activation reported in Appendix Q.”

Reason: More natural connection between the earlier observation and the later evaluation.

Preserve the chronology and the pilot's results.

Do not change the historical data, scorer correction, failed pilot gates, or distinction between historical and confirmatory evidence.

## 30. Appendix S: Limitations — PDF page 31

### LI1. Model-relative guarantees

Original anchor:

“Real durations left the envelope”

Suggested replacement:

“Actual tool durations exceeded the envelope”

Keep the counts of 6 development and 16 held-out configurations.

### LI2. Agentic coverage

Original:

“BICAS-VL activated once in autonomous trajectories, leaving the end-to-end effect undetermined.”

Suggested replacement:

“BICAS-VL activated only once in autonomous trajectories, so its end-to-end effect remains unclear.”

Reason: Direct statement of the limitation.

Do not remove or soften any limitation.

## 31. Appendix T: Reproducibility — PDF page 31

The reproducibility discussion is generally clear and natural.

Preserve:

- Frozen experimental settings.
- Audit results.
- Evidence archive contents.
- Reproducible statistics.
- Missing raw images and message arrays.
- Fixed seeds.
- Hardware and tool requirements.
- The distinction between reproducing a protocol and reproducing exact physical timings.

No targeted changes are necessary.

## 32. Appendix U: Qualitative Analysis of Agentic Execution — PDF pages 31–35

This appendix contains several expressions that sound more like generated technical reporting than natural research writing.

### QA1. Section opening

Original:

“We purposively selected complementary cases to explain how acquisition scheduling affects visual evidence.”

Suggested replacement:

“We selected cases that illustrate different ways in which acquisition scheduling affects visual evidence.”

Reason: “Purposively selected complementary cases” is unnecessarily elaborate.

Preserve the fact that these examples were selected to illustrate different cases.

### QA2. Population estimates

Original:

“Population estimates come from the frozen quantitative evaluation.”

Suggested replacement:

“We use the frozen quantitative evaluation for population-level estimates.”

Do not imply that the qualitative cases are randomly selected or statistically representative.

### QA3. Appendix U.1: Backup acquisitions

Original:

“Dynamic speculation charged both zooms at about 0.014 and 0.024 s.”

Suggested replacement:

“Dynamic speculation committed credits for the two zooms at about 0.014 and 0.024 s, respectively.”

Reason: Clearer description of credit commitment timing.

### QA4. Appendix U.1: Closing explanation

Original:

“The contrast isolates where the two unnecessary credits arose despite the same realized observation and answer.”

Suggested replacement:

“This comparison shows where the two unnecessary credits were spent, even though the realized observation and answer were the same.”

### QA5. Appendix U.2: OCR execution

Original:

“On failure, one route OCRs a top crop and another OCRs a bottom crop.”

Suggested replacement:

“If the probe fails, one route applies OCR to a top crop and another applies OCR to a bottom crop.”

Reason: Using “OCRs” as a verb sounds awkward in this sentence.

### QA6. Appendix U.2: Expenditure difference

Original:

“The three-credit difference (eight versus five) reflects this crop and OCR charge.”

Suggested replacement:

“The three-credit difference (eight versus five) comes from the cost of this crop and OCR call.”

### QA7. Appendix U.2: Interpretation limitation

Original:

“The fixed plan establishes the scheduling contrast. It leaves open which visual cues the answer model relied on.”

Suggested replacement:

“The fixed plan shows the difference in scheduling, but it does not establish which visual cues the answer model relied on.”

Preserve the limitation concerning visual reasoning attribution.

### QA8. Appendix U.3: Modeled deadline pressure

Original:

“Starting j first frees j2 to overlap p”

Suggested replacement:

“Starting j first allows j2 to run alongside p”

Preserve all mathematical notation and following timing conditions.

### QA9. Appendix U.3: Speculative acquisition

Original:

“The acquisition is the cost of protecting the deadline when the observation arrives too late.”

Suggested replacement:

“This extra acquisition is needed to protect the deadline when the observation arrives too late.”

Verify that the explanation refers to the modeled probe-failure world and the nonanticipative policy's deadline protection.

If this wording could be interpreted as the action being required by the realized scenario, retain the original or use:

“This extra acquisition incurs a cost because the deadline must be protected before the observation becomes available.”

### QA10. Appendix U.3: Accepted timing edit

Original anchor:

“the verifier accepted translation of the unstarted suffix”

Suggested replacement:

“the verifier accepted a translation of the unstarted suffix”

This is a minor grammatical improvement.

### QA11. Appendix U.3: Timing records

Original:

“The accepted rows shifted both to 0.324 and 5.399 s, preserving their 5.075 s information lead.”

Suggested replacement:

“The accepted edit moved both start times to 0.324 and 5.399 s, preserving their 5.075 s information lead.”

Reason: “The accepted rows” is internal representation terminology rather than natural paper prose.

### QA12. Appendix U.4: Duration overrun

Original:

“Neither policy had a speculative action to shift.”

Suggested replacement:

“Neither policy had a speculative action whose start time could be shifted.”

This is a minor clarity improvement.

### QA13. Appendix U.5: Elicited plan

Original:

“The example isolates the effect of eliminating a release hold in an agent-written plan.”

Suggested replacement:

“This example shows the isolated effect of removing a release hold in an agent-written plan.”

Keep the subsequent limitation that the experiment stops at evidence readiness and provides no final answer or answer-ready latency.

### QA14. Appendix U.6: Natural plan use

Original:

“This one nonconditional activation was the only BICAS-VL activation in 64 autonomous questions.”

Suggested replacement:

“This was the only BICAS-VL activation across the 64 autonomous questions, and the plan was nonconditional.”

Reason: Avoid unnecessary repetition of “activation.”

# PART V: FINAL CONSERVATIVE REVIEW

## 33. Additional patterns to inspect

After applying the location-specific suggestions, inspect the complete manuscript once more.

Look for these patterns only when they produce clearly unnatural writing:

### Pattern 1: Generic academic filler

Examples:

- “This result establishes the underlying…”
- “The resulting execution mechanism…”
- “These studies establish important foundations…”
- “This distinction motivates…”

Prefer a direct description when it can replace the generic wording without losing information.

Do not remove these expressions from mathematical proofs merely because they occur frequently.

### Pattern 2: Unnecessary nominalization

Examples:

- “The rarity of scheduler activation”
- “The computational realization”
- “The availability of valid plans”

Prefer direct verb-based sentences where the improvement is obvious.

### Pattern 3: Excessive compression

Examples:

- “On development”
- “On held-out”
- “The native contrast”
- “Every win came from expenditure”
- “Leaves end-to-end effects undetermined”

Prefer complete, naturally readable expressions.

### Pattern 4: Internal project terminology

Examples:

- “The freeze”
- “Companion cells”
- “Accepted rows”
- “Exercised the integration”

Simplify these expressions when they appear in explanatory manuscript prose.

However, retain established terms such as “frozen protocol,” “verification receipt,” and “verified root witness” when scientifically relevant.

### Pattern 5: Unnatural combinations of words

Examples:

- “Recovered waiting”
- “Durations left the envelope”
- “Absorb dispatch lateness”
- “Plans fell into these dispositions”

These are high-priority targets because they are awkward independent of whether an AI wrote them.

### Pattern 6: Mechanically structured paragraphs

Some supplementary paragraphs repeatedly introduce a result, explain what the result establishes, and then discuss why the result is important.

Only improve this structure where the phrasing is repetitive or overly formal.

Do not delete scientifically necessary explanations or limitations.

## 34. What not to do

Do not perform global replacements of words such as:

- Framework
- Methodology
- Establish
- Therefore
- Consequently
- Moreover
- Furthermore
- However
- Enables
- Demonstrates
- Exploits
- Characterization
- Frozen
- Verified
- Acquisition

These words are not inherently artificial. Their suitability depends on context.

Do not automatically shorten every long sentence. Mathematical definitions and experimental conditions sometimes require longer sentences.

Do not invent a new writing style for the paper.

Do not introduce unnecessary first-person expressions in every paragraph.

Do not replace established technical terms with less precise everyday vocabulary.

Do not substantially rewrite the abstract, introduction, or conclusion.

Do not remove repeated findings across the abstract, main text, and supplementary material merely because they are repeated. Such repetition is often appropriate in research papers.

Do not change benchmark question quotations, answer choices, labels, image text, or logged execution outputs.

## 35. Semantic preservation checks

For every modified passage, compare the original and replacement in context.

Verify that both express the same:

- Actor.
- Action.
- Condition.
- Temporal relationship.
- Causal relationship.
- Comparison.
- Scientific scope.
- Degree of certainty.
- Positive or negative finding.
- Limitation.

Pay particular attention to qualifiers such as:

- May.
- Must.
- Can.
- Only.
- Every.
- At least.
- At most.
- Under.
- Within.
- Necessary.
- Sufficient.
- Feasible.
- Verified.
- Modeled.
- Conditional.

Never remove or change these qualifiers without verifying semantic equivalence.

If any doubt remains, revert that individual edit.

The suggested replacements in this prompt are recommendations, not unconditional instructions. Scientific accuracy takes priority over applying every suggestion.

## 36. Implementation procedure

Execute the task directly in the repository.

Step 1: Inspect the current Git status and identify the LaTeX source structure.

Step 2: Read all manuscript sections and appendices.

Step 3: Locate the original passages using their text anchors.

Step 4: Apply high-confidence language edits locally.

Step 5: Perform the conservative whole-paper writing review described above.

Step 6: Inspect the complete diff.

Step 7: Revert unnecessary, overly broad, or semantically uncertain edits.

Step 8: Verify that all mathematical content, citations, references, numerical results, assumptions, and scientific claims remain unchanged.

Step 9: Compile the paper using the repository's existing compilation procedure.

Step 10: Check for newly introduced compilation errors, unresolved references, citation problems, overfull boxes, unexpected page-count changes, or violations of the conference format.

Do not fix unrelated pre-existing LaTeX issues unless required to validate your own changes. Report them separately.

Do not modify the conference style files, margins, font sizes, spacing settings, or figure sizes to compensate for longer replacements.

Do not modify experimental code, data, results, evaluation scripts, or figure-generation scripts.

Do not commit, push, reset, or overwrite unrelated user changes.

## 37. Final report

After completing the editing task, provide a concise but informative report containing:

### Summary

- Number of LaTeX files modified.
- Number of passages edited.
- Main manuscript versus supplementary edit counts.
- Sections reviewed but intentionally left unchanged.
- Compilation status.
- Original and final page counts, if available.

### Detailed change log

For every substantive language edit, report:

| File and line location | Section | Original wording | Revised wording | Reason |
|---|---|---|---|---|

Use the actual source file paths and line numbers from the repository.

### Skipped suggestions

Report any suggested edits that were skipped because:

- The source had already changed.
- The original text could not be located.
- The replacement might alter the scientific meaning.
- The original wording was already appropriate.
- The edit introduced a layout or formatting problem.

### Validation

Confirm what was actually checked, including:

- Mathematical equations.
- Theorem and proof content.
- Experimental numerical results.
- Statistical claims.
- Citations and references.
- Scientific terminology.
- Limitations.
- LaTeX compilation.
- Unrelated repository modifications.

Do not claim that the meaning is preserved merely because the paper compiles. Perform a separate semantic comparison.

## 38. Final instruction

The objective is not to maximize the number of changes.

The objective is to make the minimum necessary changes to produce clearer, simpler, and more natural research writing while preserving the original scientific meaning.

A sentence that is technically precise and already reads naturally should remain exactly as it is.

When choosing between slightly artificial wording and a replacement that may change the scientific meaning, always keep the original wording.

Proceed with the actual repository edits and validation now.