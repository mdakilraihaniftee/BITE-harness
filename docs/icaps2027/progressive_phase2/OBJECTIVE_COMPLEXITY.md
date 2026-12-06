# Objective-dependent complexity

## R1–R6

For rational offsets \(a_w\) and slopes \(b_w>0\), write \(\phi(T)=\max_w((T_w-a_w)/b_w)\). At scalar \(s\), set \(D_w(s)=a_w+b_ws\). The first physically feasible scalar is \(s_0=\max_w((L_w-a_w)/b_w)\), which may be negative. The threshold at which an active acquisition \((v,i)\) disappears is the largest over requiring target worlds of
\[
(\delta(w,v)+\tau_{wi}-a_w)/b_w.
\]
An infinite threshold is a permanent acquisition in the terminal block union. Group every equal threshold and remove the full group before evaluating it. Feasibility and charge stay constant between threshold dates while the scalar grows.

R1 is common worst case, R2 affine worst case, R3 minimizes \(s+\lambda\mathbb E[C]\) for nonnegative \(\lambda\), and R4 takes lexicographic \((s,\mathbb E[C])\). Evaluate the floor and every relevant breakpoint, reconstruct a greatest table and replay actual latency and charge. The least purchase property proves optimality. R5 reports the minimum sufficient vector per breakpoint. Maintain a coordinatewise maximum with one indexed heap per coordinate, one key per world. Decrease a key when an acquisition is removed. Fixed cap alone needs a count of violated cells.

For \(m\) worlds, \(n\) residual jobs, \(e\) edges, \(d\) coordinates and \(k\) calendar dates, an arithmetic bound after calendar construction is \(O(m^2(k+n)+m(e+n)+mn\log(mn)+mnd)\) including fixed-cap reconstruction. Maintaining the full frontier adds at most \(O(mnd\log m)\) and outputs at most \(1+mn\) vectors. R6 gives polynomial bit complexity for explicit binary rationals. Intermediate values use sums over polynomially many original rational data and a bounded number of affine and probability transformations. Products of input denominators have bit length at most the sum of their input bit lengths. There is no integer horizon requirement in the structural method. This scope is reported directly without extending the complexity claim to implicit support or other objective representations.

## C1. Strong NP-completeness of chance-deadline feasibility

For a simple CLIQUE instance with parameter \(k\ge2\), use a required unit-cost one-tick revelation, one unit-cost two-tick job per vertex, and one equally likely world per edge requiring both endpoints and the revelation. Add an equally likely dummy world requiring the revelation and two dedicated one-tick, unit-cost jobs. Set deadline 2, cap \(k+3\) and target \((\binom{k}{2}+1)/(|E|+1)\). Trivial graph inputs map to fixed yes/no instances.

A protected edge requires both endpoints to start at zero, while all worlds remain indistinguishable. In the dummy world, any such vertex costs are additional to its three compulsory costs even when the dummy misses the deadline. Therefore at most \(k\) vertices can be bought before revelation. At most \(\binom{k}{2}\) edge worlds can meet 2. The target forces that many edges and the dummy, hence a clique. Conversely launch the clique and revelation at zero. At one, pay for the at most two missing endpoints or two dummy jobs. All paths meet the cap and at least the target mass meets the deadline. The numerical magnitudes and probability denominator are polynomially bounded.

For membership in NP, guess a protected subset and verify its mass. Assign it the target deadline. Assign all other worlds a date above all finite releases, backbone finishes and separation dates plus the sum of residual durations. If any finite feasible policy exists, the terminal-required-union baseline exists by that date and buys a subset of every feasible policy's paid identities. The pointwise minimum of the baseline and the original feasible table preserves nonanticipativity, precedence, releases and protected deadlines. The finite guessed deadline vector thus has a polynomial-size feasibility check. This proves strong NP-completeness for the stated explicit rational language. The Phase 1 expected-objective hardness transfers on its embedded fixed mandatory-calendar subclass. Other general risks such as CVaR, regret, or implicit-support representations remain outside the result.
