# Timing, dispatch and information budgets

At time \(t\), history is the complete timestamped prefix of labeled backbone completions and announced availability. With a common previous dispatch, the absence of a completion in one world is informative when the other completes. Define \(\delta(w,v)\) as the first timestamp of different histories. Forever-indistinguishable worlds have \(\delta=\infty\). Completion-only history analysis depends on observing timestamps, processing complete simultaneous batches, and the controller retaining the known dispatch and outstanding operations. Other timing sources require extending the trace.

## D1 and D2

For residual job \(i\) required in \(w\), let \(\tau_{wi}\) be the longest required residual path duration from \(i\), including itself. Let \(e_w\) be its last backbone completion. The physical deadline floor is
\[
L_w=\max\!\left(e_w,\max_{i\in R_w}\max_v\{\tau_{wi}+\min(r_{vi},\delta(w,v))\}\right).
\]
An empty maximum of required-work lengths contributes zero. The local floor is the term \(v=w\). The greatest residual bound for \((v,i)\) is the minimum \(D_w-\tau_{wi}\) over requiring worlds for which that upper date is strictly below \(\delta(w,v)\). An empty minimum is infinity. A finite bound earlier than availability is a contradiction. Before separation, bound equality propagates within the corresponding history block. A finite bound for a successor supplies appropriately earlier bounds for each predecessor since the path tail includes its duration. The resulting table is therefore physically admissible whenever the deadlines dominate the floors. This realizes least acquisitions and a componentwise least sufficient budget given by coordinatewise maxima of world spends. Coordinates may be attained in different worlds.

Forever-indistinguishable worlds purchase the union of required identities in their terminal block. Only world-required jobs enter its evidence time. A separate terminal statistic is the first moment the observed history establishes completion of all obligations still possible.

## D3 and execution

TIMED policies can dispatch at any causal clock instant. INFORMATION_EVENT policies dispatch at zero, distinguishing timestamps including survival events, public or invariant release clocks, and actual completions. LOCAL_COMPLETION_EVENT policies require a local completion for every positive launch time.

For observable releases, keep the timed witness's paid identities. Retiming a selected operation to the maximum of release, actual predecessor completions and separation from every world omitting it gives a causal schedule. Each such date is no later than its timed witness start. Induction over the DAG proves causality of predecessor dates and preserves precedence and guard legality. These are information-event opportunities. The strict local contract can have fewer opportunities.

A probe finishes at 1 or 2 with an identical outcome. With cap 2 the scheduler must choose only one of two ten-tick tails. Survival at time 1 identifies the slow world. Timed and information-event completion are \((11,11)\). Strict local-event completion is \((11,12)\), giving expected \(23/2\), worst case 12. The historical original local-event scheduler is validated individually by replay.

## I1–I3

The condition \(r_{vi}>r_{wi}\Rightarrow\delta(w,v)\le r_{wi}\) removes cross-world inflation from \(L_w\), so the local perfect-information floor is matched. It is sufficient. Hidden availability can create an irreversible physical floor gap even with unlimited cap. Two local floors can be 1 and 4 while the adaptive expected value is 4. Adding a common ten-tick obligation removes that gap without making releases observable.

Positive world weights imply that matching perfect-information expected time requires attaining all individual perfect-information deadlines \(L_w^{PI}\). Matching the worst case requires their common maximum. Matching an affine maximum uses \(a_w+b_w\max_v((L_v^{PI}-a_v)/b_v)\). In each case take the greatest table's minimum sufficient vector at that target when physically feasible. No finite cap closes a physically infeasible target. The one-tick identifying probe with a two-tick first-world tail and one-tick second-world tail released publicly at 5 has critical expected cap 3 and robust cap 2. Positive expenditure penalties can retain information value even with loose hard caps. The four-world progressive completion sequence remains 200, 150, 125 and 100 for cap 3 through 6.
