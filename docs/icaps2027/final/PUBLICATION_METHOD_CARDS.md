# Method cards and prior work

| Source and checked sections | Matched component | Difference and claim boundary |
|---|---|---|
| Yu, Wang and Chen, Mathematics 2025, §§3–6, equations 10–11. Full text reviewed. | One-step base continuation, a reusable post-dispatch state, and shared draws. The post-decision arm caches the world-to-public-successor map for each state and batch. It returns the same completed batch and score. | This is an adapted component. The paper models flexible activity selection, stochastic durations, and a different priority set. Its full system and study are outside the comparison. [Full text](https://www.mdpi.com/2227-7390/13/9/1395) |
| Li and Womer, EJOR 2015, §3, Figure 2, Eq. 8, Prop. 1, §§3.2–3.3. Author-hosted full text reviewed in the preceding study, with intermittent access this turn. | One-step rollout and an included base action. | The published version includes single-job action generation, a CP base and lookup approximation. The current study evaluates guarded batches with the same base for every matched arm. [Author text](https://profiles.umsl.edu/ws/portalfiles/portal/39828815/PublishedOnline-April2015.pdf) |
| Bertsekas and Castañón, stochastic scheduling, §§2–4. Full text reviewed. | Finite-horizon cost-to-go rollout and policy improvement. | These are established ingredients. The present bound applies to irreversible charges under declared world-specific duties. [Author text](https://web.mit.edu/dimitrib/OldFiles/www/quiz.pdf) |
| Liu et al., INTENT, §§2–3.3 and Appendix D.3. Full text reviewed. | Treat future continuation expenditure as part of admission. Fixed support supplies probability-weighted future mandatory cost with factor one and a hard immediate cap. | INTENT learns transitions and models intention success, dynamic market prices and a tunable risk multiplier. This adaptation has no learned component. It admits some states outside the worst-case feasible region. [Full text](https://arxiv.org/html/2602.11541v1) |
| Ramadge and Wonham, SIAM JCO 1987, §§2–5. Full text reviewed. | A controller restricts controllable events and preserves admitted behavior under a language specification. | Budget admission has a supervisory interpretation. The algebraic slack test exploits this specific cost/obligation model. There is no general legal-language synthesis claim. [Full text](https://www.me.psu.edu/ray/me597DESandSymbolicDyn/ramadgeWonhamJan1987.pdf) |
| Pritsker, GERT, RAND RM-4973-NASA, 1966, §§II–III. Full text reviewed. | Random branching, duration and logical activation of nodes. | Relevant network precursor. The GERT transfer-function analysis supplies neither the tested actor-level ledger comparison nor this sampled-versus-exact rollout evaluation. [Full report](https://ntrs.nasa.gov/api/citations/19670022025/downloads/19670022025.pdf) |
| Müller, stochastic nonrenewable multimode RCPSP, §§2–5. Full text reviewed. | Renewable and nonrenewable capacity plus stochastic resource requirements and branch-and-cut. | Chance-constrained fixed mode allocation differs from support-wise admission on already charged and reusable IDs. Ordinary valid constraint propagation and nonrenewable-budget bounds are prior art. [Full text](https://orbit.dtu.dk/files/5704765/rap4.11end.pdf) |
| Russell and Wefald, *Principles of Metareasoning*, 1991, §§2–4. Full text reviewed. | Value of computation and computation cost as part of decision quality. | The recoverable-gap bound limits possible modeled improvement. It is not a general computation utility model. [Full text](https://iiif.library.cmu.edu/file/Newell_box00014_fld01011_doc0001/Newell_box00014_fld01011_doc0001.pdf) |
| Brown, Smith and Sun, information relaxation, §2. | Compare with a lower bound that relaxes information restrictions. | The unpenalized clairvoyant reference here relaxes nonanticipativity. Timing-aware comparisons retain published event observations. [Publisher](https://doi.org/10.1287/opre.1090.0796) |
| Ye et al., *Speculative Actions*, and TomasuLLM. | Private artifact work, matching, reuse, correctness and discard. | Artifact speculation is established. The published ICLR PDF remained inaccessible via OpenReview. The author preprint and TomasuLLM §§3.2–3.6 were reviewed. [ICLR PDF](https://openreview.net/pdf?id=P0GOk5wslg) · [Author preprint](https://arxiv.org/html/2510.04371v2) · [TomasuLLM](https://arxiv.org/html/2609.38201) |

The main benchmark separates the mandatory-charge term from candidate
generation, order, memoization, critical-path and resource workload bounds.
The generic unavoidable-expenditure bound and the specialized union bound
are mathematically equivalent. Generic incremental pruning shares the
linear constraints. Constraint deduplication is an implementation choice.
The experiment supports a conditional-scheduling characterization and an
engineering improvement over weaker bounds. It does not establish
algorithmic novelty against a competent equivalent implementation.

The earlier literature matrices retain the audit of conditional task graphs,
stochastic project scheduling, nonrenewable charges, parallel tool calls,
Banker-style allocation and private dependency execution. The official
conference call retains the December 7/14, 2026 UTC−12 schedule, double-blind
submission, and eight/four content-page limits. [Earlier matrix](NOVELTY_MATRIX.md) · [Official call](https://icaps27.icaps-conference.org/calls/cfp/) · [Reviewing policy](https://icaps27.icaps-conference.org/organisation/reviewing/)
