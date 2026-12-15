## Additional mandatory instructions: Experimental clarity, metric definitions, and reproducibility

The Results and Discussion section and Supplementary Results section must be scientifically self-contained, understandable, and reproducible. Assume that the reviewer has no prior knowledge of our codebase, internal method names, experimental protocols, or development history.

### 1. Clearly define all evaluation metrics and units

Before presenting any experimental comparison, introduce the relevant evaluation metrics using simple and precise definitions consistent with the problem statement and methodology.

Clearly explain:

- **Acquisition expenditure (credits):** What one credit represents, how acquisition costs are assigned to different tool actions, when expenditure is committed, and how failed calls, speculative calls, retries, and cancelled actions are accounted for. Distinguish acquisition credits from monetary costs, token consumption, and raw tool-call counts.
- **Unnecessary acquisition expenditure:** How committed acquisitions that are not required in the realized observation scenario are identified and measured.
- **Evidence-ready latency (seconds):** The exact starting and ending events used to measure the time until the required evidence becomes available.
- **Answer-ready latency (seconds):** The time until the final agent-generated answer becomes available. Explain how it differs from evidence-ready latency.
- **Joint scheduling success (%):** The precise combination of evidence completion, deadline compliance, and budget compliance. Do not confuse scheduling success with answer correctness.
- **Deadline compliance (%):** The proportion of configurations completing the required evidence within their assigned deadlines.
- **Budget compliance (%):** The proportion of executions respecting their assigned acquisition budget.
- **Failure-aware latency loss (seconds):** Explain the frozen failure-penalty definition, including why unsuccessful executions receive a penalty of \(D+10\) seconds.
- **Answer accuracy (%):** Explain the scoring procedure, benchmark-specific evaluation, scoring coverage, and treatment of failed or unscorable answers.
- **Verification overhead (milliseconds):** Specify which scheduling or verification operations are measured and whether their computational overhead is included in wall-clock execution latency.
- **Lower-bound improvement and optimality-gap closure:** Define the mathematical objective, reference optimum, original gap, strengthened gap, and criteria for complete or material gap reduction.

Use mathematical definitions where they improve clarity. Maintain consistency with the notation \(B\), \(D\), \(C_\omega^\pi\), \(T_\omega^\pi\), and \(\mathcal{M}_\omega\) introduced in the problem statement.

Do not introduce unnecessary metrics that do not contribute to the scientific objectives.

### 2. Explain the experimental design

Provide a compact experimental setup in the main paper and a comprehensive description in the supplementary material.

The experimental design must clearly explain:

- The practical PARSEC-VL agentic environment and its relationship to BICAS-VL.
- The deployed vision-language model and external visual tools.
- The eight visual reasoning benchmarks and their relevance to conditional information acquisition.
- How benchmark-grounded investigation plans were constructed.
- How AI-generated investigation plans differ from externally constructed investigations.
- How observation scenarios, action dependencies, guards, resource demands, and acquisition costs were defined.
- How the two operating points were constructed and what scientific conditions they represent.
- How budgets and deadlines were determined and frozen.
- How tool-duration estimates and conservative duration envelopes were calibrated.
- How the main development and independent confirmation populations were selected.
- How historical exposure, question overlap, content overlap, and image overlap were excluded from the independent population.
- How matched configurations, randomization, execution waves, and hardware deployments were controlled.
- How modeled experiments differ from physical tool execution, live-shadow validation, and full autonomous-agent execution.

Explicitly distinguish the unit of statistical analysis from the number of experimental executions. For example, 128 configurations from 64 investigations evaluated at two operating points do not constitute 128 independent investigations.

Explain why each experiment is necessary and which methodological contribution it evaluates.

### 3. Clearly define all baselines and ablation variants

Do not expect reviewers to understand internal names such as B3, B7, B8, B9, B6R, or VTO.

Use meaningful scientific names in the main paper and provide their exact implementation mappings in a supplementary table.

For each baseline and ablation, explain:

- Its scheduling principle.
- Whether speculation is permitted.
- Whether acquisition budgets are reserved.
- Whether information-dependent commitment timing is considered.
- Whether a verified conditional schedule is constructed.
- Whether elastic execution is enabled.
- Which component differs from BICAS-VL.
- Why the comparison is scientifically meaningful.

In particular, explain the differences between non-speculative ready-action scheduling, dynamic speculative scheduling, protected verified execution, EarlyCommit, and the final BICAS-VL method.

Distinguish externally published methods from our internally implemented comparison policies. Do not misrepresent an internal baseline as an exact implementation of a published competing method.

For matched ablations, explicitly state which components remain unchanged so that reviewers can understand what mechanism the comparison isolates.

### 4. Document all hyperparameters, coefficients, and experimental constants

Inspect the actual frozen configuration files, protocol manifests, and source code to identify every parameter relevant to reproducing the reported results.

Create a comprehensive supplementary hyperparameter and experimental-configuration table containing:

| Parameter or symbol | Meaning | Final value | Unit | Selection rationale | Applicable experiment |
|---|---|---|---|---|---|

Include, where applicable:

**Scheduling parameters**

- Acquisition budget \(B\).
- Evidence deadline \(D\).
- Resource capacities \(K_k\).
- Action durations \(d_a\).
- Acquisition costs \(c_a\).
- Scenario probabilities \(p_\omega\).
- Release times and guard conditions.
- Conservative duration-envelope coefficients.
- Scheduling and commitment margins.
- Verification computation allowance.
- Policy-search limits and timeouts.
- Candidate-generation limits.
- Elastic transformation parameters.
- Information-protection coefficients, if applicable.
- Timing tolerances and numerical precision.

**Agentic system parameters**

- Vision-language model name and exact revision.
- Model precision and context length.
- Temperature, top-p, and other generation parameters.
- Maximum generation length.
- Number of agents and concurrent workers.
- Tool-call limits.
- Model-request limits.
- Communication-message limits.
- Per-agent and global budgets.
- Autonomous trajectory deadlines.
- Retry limits and failure-handling rules.
- External tool model configurations.

**Statistical and evaluation parameters**

- Significance level.
- Noninferiority margin of 0.5 seconds.
- Failure penalty of 10 seconds beyond the evidence deadline.
- Bootstrap confidence level and number of resamples.
- Randomization and population-selection seeds.
- Multiple-testing procedure.
- Tie-handling rules.
- Statistical aggregation method.
- Duration-stress coefficients.
- Optimality-gap improvement thresholds.

Retrieve all remaining values directly from the authoritative frozen evidence. Do not guess values or copy superseded configurations.

Clearly distinguish algorithmic hyperparameters, experimental workload parameters, evaluation constants, and infrastructure settings.

Explain whether parameters were theoretically motivated, empirically calibrated, inherited from the existing agentic system, or frozen before the principal evaluation.

Do not imply that parameter sensitivity was experimentally evaluated unless the corresponding experiment actually exists.

### 5. Make every table and figure self-contained

Every table and figure must be understandable without reading the entire supplementary material.

Ensure that:

- Every metric has an explicit unit.
- Every abbreviation is defined.
- Every percentage has a clear denominator.
- Every improvement has an identified reference method.
- Every statistical interval specifies its interpretation and confidence level.
- Every mean, median, maximum, or percentile is explicitly identified.
- Every sample size identifies whether it represents investigations, scenarios, configurations, actions, trajectories, or certificates.
- Every arrow indicating higher or lower is better is explained.
- Every figure distinguishes modeled and physically measured results.
- Every error bar or shaded region has a defined meaning.
- Every missing or unavailable value is explained.

Do not use ambiguous headings such as “Cost,” “Time,” “Success,” or “Improvement” without defining what they measure.

Prefer precise headings such as:

- Committed expenditure (credits) ↓
- Evidence-ready latency (s) ↓
- Failure-aware latency loss (s) ↓
- Joint scheduling success (%) ↑
- Unnecessary acquisition expenditure (credits) ↓
- Verification overhead, p99 (ms) ↓

When bolding the best results, ensure that the highlighted comparison is scientifically appropriate and does not conceal trade-offs.

### 6. Explain the statistical evaluation properly

Clearly describe the three frozen principal hypotheses, H1–H3, including their endpoints, comparison methods, statistical procedures, and decision criteria.

Explain:

- Why paired comparisons are used.
- Why the investigation is the statistical analysis unit.
- How results from the two operating points are aggregated.
- How unsuccessful configurations are handled.
- How wins, losses, and ties are determined.
- How confidence intervals and p-values are computed.
- How the fixed-sequence hypothesis-testing procedure controls the principal statistical claims.
- How independent confirmation replicates the main findings.

Distinguish statistical significance from practical significance.

In particular, do not confuse the 73% median paired relative latency reduction with a percentage calculated from the separate method-level medians.

Do not describe a nonsignificant difference as equivalence. Restrict latency noninferiority claims to the actual prespecified endpoint and margin.

### 7. Connect experimental settings to the methodology

The experimental setup must not read like an unrelated infrastructure description.

Explain how each important experimental condition corresponds to the research problem:

- Budget restrictions evaluate acquisition efficiency.
- Deadline restrictions evaluate the necessity of speculation.
- Resource capacities evaluate contention-dependent information availability.
- Observation outcomes evaluate conditional action necessity.
- Conservative duration estimates evaluate verified scheduling.
- Early physical completions evaluate elastic execution.
- EarlyCommit evaluates the value of delaying irreversible acquisition decisions.
- Held-out investigations evaluate reproducibility beyond the development population.
- Agent-generated plans evaluate practical applicability to AI-generated workflows.

After each principal result, provide a specific scientific finding that explains what the result establishes about the proposed methodology.

Do not merely repeat numerical values from tables.

### 8. Include sensitivity and robustness evidence

In the supplementary results, include all available valid sensitivity experiments concerning:

- Different duration-stress coefficients.
- Different operating points.
- Failure-penalty sensitivity.
- Different investigation mechanism families.
- Different datasets.
- Mixed-duration conditions.
- Individual action overruns.
- Scheduling and verification overhead.
- Component ablations.
- Successful-configuration-only comparisons.
- Acquisition savings under matched commitment interventions.
- Independent population confirmation.

Explain what remains stable, what changes, and why.

Do not perform new experiments, alter frozen parameters, or select evaluation settings based on favorable outcomes. Clearly label any additional descriptive analyses derived from existing records.

### 9. Balance clarity against the four-page limit

The main Results and Discussion section has approximately 1.5 pages, or three columns, including text, figures, and tables.

Therefore:

- Define essential metrics in a short experimental-setup paragraph.
- Explain the principal baselines concisely.
- Include essential units and definitions directly in table headers and captions.
- Present only the parameters necessary to interpret the principal results.
- Reference detailed supplementary experimental settings, metric definitions, hyperparameters, and statistical methods.
- Keep complete per-dataset settings, model configurations, calibration procedures, and reproducibility details in the supplement.

The supplementary material should contain dedicated subsections for Experimental Design, Evaluation Metrics, Baselines and Ablations, Hyperparameters and Configuration, Statistical Evaluation, and Reproducibility.

Use meaningful LaTeX labels and cross-references so reviewers can locate these details immediately.

### 10. Mandatory final consistency audit

Before completing the manuscript, independently verify that:

- Every reported number matches its authoritative experimental source.
- Every metric is defined before or at its first use.
- Every coefficient and hyperparameter has a documented value or clearly identified derivation.
- Every numerical improvement has the correct comparison baseline.
- Every result uses the correct population and denominator.
- Every table and figure uses consistent units.
- All mathematical symbols agree with the problem statement and methodology.
- Main-paper and supplementary results are numerically consistent.
- Modeled, physical, and autonomous-agent results are clearly distinguished.
- No material limitation is concealed by aggregation or selective reporting.
- No unsupported generalization, optimality, or end-to-end performance claim is introduced.

Produce a machine-readable provenance table mapping each published numerical result to its source file, aggregation procedure, population, metric definition, and manuscript location.

Complete all manuscript content in LaTeX, generate publication-quality figures from the frozen experimental records, resolve all cross-references, and compile the main paper and supplementary document.

The final objective is to ensure that a reviewer can understand exactly what was measured, how it was measured, why the experimental settings were chosen, and what scientific conclusion the result supports—without needing to inspect our source code.
