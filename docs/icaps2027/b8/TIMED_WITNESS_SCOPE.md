# Timed witnesses and duration relaxation

## Statement

Fix a finite conditional investigation with fixed obligations, outcomes, guards, precedences, artifact availability rules, releases, nonnegative irreversible acquisition charges, and renewable resource capacities. Let each action have a positive, start-independent duration that is the same across worlds. The controller can schedule timer decisions and defer the use of completed results. Consider two duration vectors (d') and (d) with (d'_i le d_i) for each action. Every feasible nonanticipative policy under (d) has an emulation under (d') with the same starts and paid sets in each world. The same deadlines and budget caps remain feasible.

## Proof

For each action started at (s_i), reserve its original interval ([s_i,s_i+d_i)) and place its virtual completion at (s_i+d_i). Start the physical action at (s_i) in the shorter model. Keep its outcome, artifact, and completion hidden from the emulated controller until the virtual completion. Process the virtual completions before starts at a shared timestamp.

Order the original policy's decision epochs and the union of its completion and public release epochs. At the first epoch, both controllers have identical observations and allocation state. Inductively, having made identical earlier starts, the virtual controller sees identical completions and outcomes at the current epoch. Both controllers therefore make the same decisions. A prerequisite that had completed by a given start remains available then. Guard and evidence-adoption legality follow from the preserved virtual history. Each true resource interval is a subset of its reserved interval, so no resource is oversubscribed. Paid sets and charges are identical. Any controller-certified terminal completion occurs at the original epoch, with every required artifact physically ready.

It follows by inclusion of feasible start-table and paid-set projections that a necessary acquisition, necessary upper bound on a start, or infeasibility proved in the shorter model also applies to the longer one. The statement is semantic. Two incomplete engines can discover different facts even when both are sound.

## Restrictions and counterexamples

- Under the strict local-completion dispatch contract, a policy that waits until time 2 after a probe of length 2 may lose its sole legal dispatch epoch when the probe takes length 1. The timed executor can retain the original epoch. The test checks that the original table is legal in the slow local-event model and fails independent local-event verification in the shorter model.
- A fixed critical action occupies a unit-capacity resource on ([1,2)). A second action of duration 1 fits at time 0 or 2, but conflicts if it starts at 0.5. A tail depending on the critical action makes its early start essential. This refutes unrestricted bisection on safe start times.
- If an immediate greedy scheduler uses earliest completions to select a different action, it can seize a pool a protected action would have used. Feasibility of an upper-vector greedy rollout certifies that specific modeled behavior. The emulation proof requires protected dates or a newly verified continuation.
- Start-dependent service times, contention that changes durations, retry, missing artifacts, and unexpected outcomes can invalidate this envelope. An empirical quantile describes a prediction interval. Its endpoint does not certify a lower or upper duration bound.
- Each continuation is verified as a joint table. Verifying obligations in isolation does not certify simultaneous dispatch, cumulative resource demand, shared history, or a pathwise budget.

## Use in B8

The independent cumulative-capacity and nonanticipativity verifier checks feasibility under a declared deterministic vector. Duration values are ceiled to milliseconds and deadlines floored. In ample capacity, the existing normal form and latest-start oracle can supply a candidate. In finite capacity, structural facts suggest dates and never authorize a start by themselves. B8 checks a bounded set of candidate changes to the full table. It carries the verified incumbent into execution, retains protected start dates on early completions, and checks an observation-conditioned table before dropping a reserved purchase.

The reported CPU experiments use frozen nominal E0 values as the declared vector. The physical correctness claim is conditional on resource and artifact assumptions, modeled support, and completion by protected dates. No hard physical timing bound was established. Missing witnesses, bounded search, and envelope violations have separate dispositions. Returning from an empirical conservative vector without a witness does not establish infeasibility of the nominal or physical problem.

The exact reference wrapper uses the existing TIMED causal event search for supported start-independent, invariant-duration models. Under a fixed deadline and integer credits, a penalty larger than the feasible time range times the sum of integer world weights encodes lexicographic expected-charge then expected-completion minimization. The closest nonzero expected-charge change is at least one divided by that sum. Runtime candidates at general timers still need independent verification. The CPU tests also check no hidden-world action diverges before distinguishable observations, retries remain charged, and modeled completion and real scheduler overhead are reported separately.
