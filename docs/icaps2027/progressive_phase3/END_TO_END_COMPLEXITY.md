# Representation-sensitive complexity

Let \(m\) be worlds, \(n\) residual identities, \(I\) mandatory incidences, \(d\) charge dimensions, \(E\) physical observable records, \(K\) grouped thresholds and \(U\le mn\) removed cells. The fixed model also includes backbone operations, DAG edges, guard entries and all explicit physical world data. Their scans and release compilation must be counted.

| Component | Arithmetic/comparison bound | Principal extra storage |
|---|---|---|
| Compact history topology | Sort event dates and canonical batches, process emitted memberships only. With bounded symbol comparison a conservative \(O(E\log(E+1)+m\log(m+1))\) plus input scan | \(O(E+m)\) topology, membership and event working set |
| Binary lifting | \(O(m\log m)\) | \(O(m\log m)\) |
| Supplied explicit partitions | One scan per explicit partition, plus topology and lifts | Linear topology and explicit input accounted separately |
| Compatibility separation matrix | \(O(m^2\log m)\) with all-pairs consistency checks | \(O(m^2)\) matrix and pairs |
| Physical floors | \(O(mn)\) after physical tails and release inputs | \(O(m)\) per job, explicit world tails/releases retained |
| Greatest table | \(O(I\log m+mn)\) | \(O(mn)\) expanded starts or proof accumulators |
| Common thresholds | \(O(mn)\), plus \(O(U\log U)\) grouping | \(O(mn)\) including removals |
| Heterogeneous thresholds | \(O(nm\log^2m)\) plus grouping | \(O(m\log m)\) per operation plus output |
| Nonanticipativity / release observability | \(O(mn)\) | \(O(m)\) aggregation per identity |
| Budget-only scalar sweep | \(O(Ud+md)\) once grouped | \(O(md+U)\) |
| Full frontier | \(O(Ud\log m+Kd+md)\) after grouping | \(O(md+Kd+U)\) |
| Local proof | Split-event checking \(O(E\log m)\), independent recurrences, scalar sweep and one physical replay | Explicit proof/output data plus an independent per-job affine working set |

Dictionary and set operations use their ordinary amortized hashing assumptions. A deterministic comparison implementation can replace them with ordered maps and pay their logarithmic costs. The raw timed path visits neither a full \(m^2\) separation matrix nor a dense stream of complete partition labels. Actual original finite-capacity replay has separate cost. Guard evaluation, material precedence and hash serialization are additional input-sensitive work. Envelope crossings use ratios of differences of input-derived slopes and intercepts. Dates and tail sums, caps, probabilities and total expenditure use exact rational arithmetic with polynomially bounded bit lengths for explicit binary data. Big-integer cost is separate from arithmetic counts. No universal wall-time or memory superiority is claimed.
