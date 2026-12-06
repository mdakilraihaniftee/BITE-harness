# Unified notation (Section 125)

| Symbol | Meaning |
|---|---|
| W, w, v, u | finite set of worlds (scenarios); p_w > 0 their rational masses |
| N, o, i, j, h | identities (operations); h a backbone observation |
| H | mandatory common backbone (observations) |
| M_w | mandatory (evidence) set of world w |
| P_w^π | identities acquired (launched and paid) by policy π in world w |
| s_{w,o}^π, T_w^π | start of o in w; evidence-ready completion max_{o ∈ M_w} (s + p) |
| p_w(o), r_w(o) | duration (positive, A7) and release of o in w |
| c(P), c_j(P) | irreversible charge of a paid set (vector coordinates j) |
| a_{o,r}, k_r | demand of o on renewable pool r; capacity of pool r |
| D = (D_w) | conditioning deadline vector; ray D + t·d with d ≥ 0, t ∈ I |
| ℓ_w(o), x_w(o) | required tail of o in w; x_w(o) = D_w − ℓ_w(o) |
| δ(w, v), δ^π(w, v) | first-distinction date (normalized; actual under π) |
| H_{wv} | backbone observations whose (duration, outcome) differ between w and v |
| E_{w,o}, L_{w,o} | necessary earliest and latest starts (facts EARLIEST, LATEST) |
| SEP(w, v) | necessary lower bound on δ^π(w, v) |
| q_{v,o}(D) | greatest start table (T1); P_v^D = M_v ∪ {o : q_{v,o}(D) < ∞} |
| B_j^min(D) | minimum sufficient budget coordinate j (MB) |
| z_{w,o} | master acquisition indicator |
| θ_w | cut threshold D_w + hi·d_w on the core coordinates |
| core | the deadline coordinates a certificate reads |
| OPT | exact original optimum (expected E[T + λ c] or robust max T) |
| X6 | Phase 2 strongest expected bound (threshold cells) |
| X7 | master with normalized implications only (no engine conflicts) |
| X9 = LE | master with level-E engine cuts |
| X10 | scenario-group packing (restricted-support exact references) |
| X11 | max(X6, X9, X10) |
| B4 | deadline-only pairwise coupling baseline |
| LA–LE | engine levels A (normalized) … E (conditioned + energetic + shaving) |
