# Benchmark protocol (Additional Phase 3; task Sections 115–137, 174)

**Preregistration.**

- File: `outputs/parsec_vl/icaps2027-capacity/additional-phase3-20261205-r2/preregistration.json`, sha256
  `f5cd883c770615e4a7ec1288c8815efba08d96d3ea24cd667c86aa9cd60faa13` (also in `preregistration.sha256`).
- It was written by the `freeze` action **before** any stage ran. It fixes:
  - the source identity (sha256 of 20 research modules);
  - the method constants;
  - the protocol;
  - the material criterion;
  - the primary metric;
  - every population's ids and sha256.
- The stage runner refuses to resume a stage whose identity differs. Changing a method requires a new run directory;
  this is why r1 was superseded rather than patched.

## Protocol constants (from the preregistration)

| parameter | value |
|---|---|
| main seed / development seed | 20270931 / 20270917 |
| workers / solver threads | 6 / 1 (`OMP_NUM_THREADS=1`) |
| exact original reference | 400 000 states, 30 s |
| expected hierarchy (X5/X6) | 20 s |
| engine rounds (level E) | 20 |
| master | 2 000 000 nodes; cut loop 25 iterations / 30 s |
| scenario groups | `m ≤ 4` worlds, 10 s per group reference |
| pair reference (B4) | 10 s |
| symbolic | 30 s per query |
| material criterion | `(g_old − g_new)/g_old ≥ 1/2`, exact rationals; CLOSED when `g_new = 0` |
| primary metric | `X11 = max(X6, X9, X10)` vs `X6`, against the exact original expected optimum |
| isolation | CPU only; no GPU, network, paid service, model execution or live tool execution |

## Populations

All populations are distinct by name-stripped exact fingerprint (100/100, 144/144, 80/80, 48/48, 29/29).
Isomorphism classes were not computed.

| letter | name | count | role | composition | sha256 (prefix) |
|---|---|---:|---|---|---|
| A | analytical witnesses | 29 | development / illustration | W01–W28 incl. W23b; 88 hand-derived checks; 2–3 worlds, 2–5 identities, 1–4 pools | 9b6ddbad1487 |
| B | retained flexible models (Phase 2) | 140 | regression / retrospective | 105 TIMED, 35 local-event; 80 with budgets | Phase 2 digest |
| C | focused gap diagnosis | 40 | retrospective | 29 substantive + 10 residual + robust (6, overlapping) | ids in preregistration |
| D | fresh tiny | 100 | **confirmatory** | 2–4 worlds, 4–6 identities, 1–2 pools; 37 local-event; 62 budgets | 8f254023dc6f |
| E | development | 48 | development | 16 families; seed 20270917 | 382f020dd14a |
| F | fresh interaction | 144 | **confirmatory** | 16 interaction kinds × 9 (blocked observation, multiple distinguishing, competing chains, shared vs dedicated, high-demand mandatory, tight/overlapping private, forced purchase, cost magnitude, binding/actor budget, progressive stages, timing-dependent, common commitment, sufficiency change, optional dispatch) | 2ed63d2f0383 |
| G | broader sampled | 80 | **confirmatory** | 12 topology families (independent, chain, fork-join, shared prefix, deep, wide, terminal, dense, sparse, bottleneck, multi-resource, compulsory); 2–4 worlds, 3–9 identities, 1–3 pools; 6 rejected as UNSUPPORTED (public releases) | 8f952626e588 |
| H | historical open intervals | 57 | supporting | positive-width intervals of the 348 reconciled records | Phase 2 records |
| I | PSPLIB overlays | 48 × 2 overlays | supporting / external | j30 instances from the local archive (no download) | Phase 2 selection |
| J | symbolic structures | 24 | bounded verification | the 24 witnesses with timed dispatch, ≤ 3 worlds and ≤ 5 operations, plus group arithmetic for m = 3, 4 | 494855a00266 |
| K | scaling | 18 | cost | 4–64 worlds, 8–128 identities, 1–4 pools | 83918992129e |

## Negative controls (Section 123)

- **Witnesses where no improvement is the correct answer:**
  - W02: delay without acquisition;
  - W15: dedicated capacity;
  - W23b: ambiguous order;
  - W26: circular control;
  - W27: ample capacity.
- **Corruption suite:** 48 classes and 18 controls. Controls must be accepted and every corruption detected.
- **Symbolic controls:** each property has a SAT control (for example the overweight group packing with weight 2).
- **Fresh populations:** the 212 confirmatory models with no X6 gap serve as an implicit control. No bound may
  exceed OPT there either.

## Baselines and ablations (Sections 128–132)

| arm | definition |
|---|---|
| X6 | Phase 2 strongest expected bound (repaired) |
| B1 | deadline floors only |
| M0 | Phase 3 master with Phase 2 cuts only (no engine) |
| LA | master + engine level A (normalized `SEP0`), conflicts and implications |
| LB | + resource orders (ordinary resource reasoning) |
| LC | + conditioned separation |
| X7 | level-D implications only (charge coupling through forcing) |
| LD = X8 | level D conflicts + implications |
| LE = X9 | level E (iteration, closure, shaving) |
| X10 | scenario-group packing (reference-dependent, `m ≥ 3`) |
| B4 | deadline-only pair coupling (reference-dependent; equals the full problem when `m = 2`) |
| X11 | `max(X6, X9, X10)` |

The *first improving arm* is the first arm in the order LA, LB, LC, X7, LD, LE, X10 whose value strictly exceeds X6.

## Reporting rules

- Exact rationals throughout. Binary-fraction residues are reported as such.
- Gap classes are reported against the **repaired** X6.
- Closures are attributed separately to:
  - the new structural mechanism (X7/LD/LE);
  - ordinary resource reasoning (LB);
  - generic exact references (X10).
- Distributions are given as quantiles (T14, F-figures). No result is reported as a mean alone.
