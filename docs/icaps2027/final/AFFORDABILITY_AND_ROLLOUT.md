# Affordability and rollout properties

## Irreversible fixed obligations

Let \(P\) denote paid operations, \(A\) new eligible identities, \(M_w\) the
necessary identities in compatible world \(w\), and \(B_j\) the capacity
of coordinate \(j\). Each operation has a fixed nonnegative additive cost
vector and reuse requires the same validated identity and arguments.

\[
\sigma_{w,j}=B_j-c_j(P\cup M_w),\qquad
\Delta_{w,j}(A)=\sum_{i\in A\setminus M_w}c_j(i).
\]

For disjoint \(P,A\), the cost of \(P\cup A\cup M_w\) is the sum of the cost
of \(P\cup M_w\) and \(\Delta_{w,j}(A)\). Violating a slack inequality
means the paid batch and necessary future work exceed that coordinate even
if all other work stops. If all inequalities hold, each world's remaining
obligations are affordable. A nonanticipative continuation can finish probes,
then work in dependency order, subject to valid closures, resolvable guards,
successful required operations, feasible individual renewable demands,
eventual resource availability, progress and no obstructing deadlines.
The equivalence is about fixed obligations. Correctness of the resulting
visual evidence is a separate property.

## Reservations and concurrent use

Live usage \(C\) includes charged and pending expenditure, including
unrelated work. Declared IDs \(D\) covered by paid or pending reservations
satisfy \(C+c(M_w\setminus D)\le B\) in every compatible world.
Settling a reservation preserves both quantities. Cancelling a pending
reservation reduces usage and restores at most that amount of obligation.
Support narrowing removes inequalities. External charges change usage
without crediting an identity. The latest check and mutation are under the
same ledger lock. A recoverable state with cancellable promises can lie
outside this reservation-preserving invariant.

## Candidate construction

At a fixed public state each new ID adds nonnegative resource and budget
debits. No extension can repair an unaffordable partial batch. Identical
constraint masks use the tightest slack, and a dimension that cannot bind
on the ready set can be removed. Ascending identity traversal enumerates
each feasible subset once. An independent candidate check enumerates
combinations, computing the full union obligation per compatible world.
Later observations can relax the applicable inequalities.

## Continuation bound

After a candidate, any completion in a world charges at least the union of
paid work, the candidate and that world's required work. Ignoring guards,
worker contention and adoption delays, remaining mandatory dependency chains
yield an optimistic finish time. A completed node contributes zero residual,
a running node contributes its remaining duration, and an unstarted node adds
its duration after the longest optimistic predecessor. The world-specific
sum of this time bound and unavoidable charges bounds both the optimal
continuation and the specific base policy. Combining worlds by the declared
weights preserves the bound. Replacing an evaluated world's lower bound with
its realized base-policy continuation score also preserves it.

The base batch is evaluated first. Remaining candidates use canonical
traversal order independent of the generator. A lower bound equal to the
incumbent can be discarded without changing this tie rule. This equivalence
applies when evaluation completes. A deadline uses the protected base.
Common-random-number samples estimate an objective and may select another
batch. The certified exact result uses every finite world.

## Rollout improvement

Including a proper base action and evaluating each continuation exactly
provides a local policy-improvement inequality. Induction over the finite
event horizon gives no worse expected operational value under the same
model and objective. Finite nonrepeatable operations, positive durations
and waiting only with work in flight give a finite horizon. Completion
additionally relies on the affordability assumptions. The hidden world
chooses a simulated successor. The base policy sees only that successor's
public state and consistent support. Model error, outcome changes after a
decision, unmodeled delays and planning time are outside the operational
improvement theorem.
