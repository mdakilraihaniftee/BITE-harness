# Additional Phase 3 handoff (for the planner and the independent reviewer)

Every number below comes from the frozen r3 run (`NUMBERS_FREEZE.json`) or from
direct analysis of its stored records.

## Where the remaining gap actually is

On the 140 flexible shared-capacity models, which all have exact optima:

* **Robust:** all Phase 2 bounds together are tight on 134. The 6 open gaps
  (flex-019, 043, 070, 099, 131 and 139) are absolute gaps of 1 or 2 on models
  with at most 4 worlds and at most 6 operations.
* **Expected:** X6 is tight on 101, leaving 39 gaps with a median relative gap
  of 2% and a maximum of 15.6%.
  * In **34 of those 39**, X5 is *exact*: 24 attained and 10 closure.
  * In **34 of the 39**, the robust bound is tight.
  * So the loss lies **in the deadline-vector relaxation `F` itself**, not in
    computing over it. `F` judges a deadline vector by per-world windows and
    per-world energy. It never requires one common pre-separation schedule to
    realize all worlds' completions at once.
  * The split by origin is 21 sampled and 18 structured, so this is not an
    artifact of the witness families.
* **Historical:** no Phase 2 lower bound beats the reconciled lower bound
  (0/348). The 57 open historical intervals improve only from the policy side
  (7 upper bounds).
* **PSPLIB:** 1/48 on each overlay.

## Answers to §186

1. **Strongest remaining mathematical opportunity.** The cross-world coupling
   gap of the expected deadline relaxation (34/39 flexible gaps with exact X5).
2. **Theorem deserving further development.** The X-hierarchy (X-T/X-M/X-C plus
   subset roots), extended from per-world feasibility to *pairwise
   shared-prefix* feasibility.
3. **Proved result needing stronger independent confirmation.**
   * Lemma D (event-driven dominance) is written as a sketch.
   * Theorem P4's zero-crossing completeness is proved and sampled (V7), but
     V7 is not symbolic.
   * Both need human proof review.
4. **Greatest publication risk.** Practical impact is small on archived and
   external instances. A reviewer may see the gains as confined to generated
   shared-pool models.
5. **Empirical finding needing external validation.** That X6 improves Phase 1
   on 41/183 fresh models (32 sampled). It needs a non-generated
   shared-observation benchmark with exact references.
6. **Negative results that should terminate directions.**
   * Historical lower-bound improvement (0/348): stop.
   * Separator and interval work: complete, and BLN-equivalent.
   * Guided realization as a heuristic: it loses on matched budgets.
7. **Assumptions that could realistically be weakened.**
   * INFORMATION_EVENT dispatch in Reference D.
   * Public releases.
   * Positive slopes (allowing zero slopes through `+∞` offsets is already
     supported).
8. **Too costly or speculative.**
   * Stochastic durations beyond explicit support.
   * Multi-mode work.
   * Polynomial exact X5 in general; earlier phases proved hardness.
   * Production or live-tool evaluation.
9. **Principal emphasis.**
   * Start transfer and W-validity.
   * Theorem P with global certificates.
   * The world-subset expected conflicts X3–X6.
   * The flexible exact reference as the validation instrument.
10. **Supplementary.**
    * The separator repair (BLN).
    * W3(a–c).
    * Guided realization.
    * The symbolic V1–V10 checks.
    * PSPLIB overlays.
    * Historical reconciliation.
11. **Remaining implementation defects.** None known in the frozen modules.
    Mechanisms B and D are not implemented. There is no packaged
    expected-objective certificate; X2–X6 are recomputable but not packaged.
12. **Remaining evidence gaps.**
    * 22 X5-stalled fresh models.
    * Reference D's scope is limited to `m ≤ 3`, `N ≤ 7` on development and
      fresh models.
    * No human review.
    * Three literature items need manual full-text checks.
13. **Most valuable single objective.** See below.
14. **What should stop major development.** The stop criterion below fails, or
    the new cuts move none of the 57 open historical intervals and none of the
    PSPLIB overlays.

## Proposed Phase 3 objective

**Principal research question.** Can the expected deadline relaxation be
strengthened to account for the common pre-separation schedule shared by
indistinguishable worlds, and does this close the coupling gap that X5 provably
cannot close?

**Candidate theorem (to be proved or refuted).**
* **Setting.** For worlds `w, v` and a deadline vector `D`, let
  `F₂(w, v)` hold iff:
  * there is a single launch table on `[0, σ)`, where `σ = δ(w, v)` is the
    earliest distinguishing completion, feasible for both worlds' cumulative
    capacities and windows;
  * each world's suffix passes the W3 energetic test given that prefix.
* **Claim (a).** Every original completion vector lies in `F ∩ ⋂_{w,v} F₂(w, v)`.
* **Claim (b).** This set is upward closed.
* **Claim (c).** The X-T/X-M/X-C machinery therefore carries over unchanged,
  giving valid strict cuts.

**Relationship to Phase 2.** It reuses Theorem W, Lemma X-T and the cover and
cut-generation masters. It replaces the per-world feasibility oracle with a
pairwise oracle.

**Mathematical assumptions.** A1–A12 of `ASSUMPTION_LEDGER.md`. TIMED dispatch.
Separation is derived from the normalized backbone (Fact S makes `σ` a valid
lower bound on the true separation).

**Existing supporting evidence.** 34/39 expected gaps with X5 exact. Robust
bounds are already tight in 34 of them, so the missing information is
cross-world.

**Known counterexamples.** None yet. A risk: if the realized separation is
later than `δ`, the true shared prefix is *longer*. Using `δ` therefore only
weakens the cut, which keeps it valid.

**Potential proof strategy.**
* Restrict any original policy to `[0, δ(w, v))`. By Facts N and S it is a
  common launch table there.
* Its suffixes satisfy per-world W3 windows.
* Upward closure holds as in X-M, because enlarging `D` only relaxes windows
  and forcing.

**Closest prior-art risk.**
* Stochastic programming with conditional nonanticipativity (Goel–Grossmann;
  Colvin–Maravelias), where pairwise scenario coupling is standard.
* CSTN π-dynamic consistency (pairwise label reasoning).
* The differentiation would rest on combining coupling with cumulative
  energetic suffix reasoning and on the expected-bound use.

**Required implementation.**
* A pairwise prefix oracle: exact for tiny prefixes (CP or enumeration),
  otherwise a relaxed energetic version.
* Integration into X4/X5 masters.
* A pairwise conflict certificate.

**Required independent reference.** Reference D, which is already available,
plus Reference A for deadline-vector feasibility.

**Required benchmark populations.**
* Population D (140) and the 39 gap models as the primary target.
* A fresh frozen shared-pool population with Reference D coverage.
* The 57 open historical records.
* Both PSPLIB overlays.

**Scientific acceptance criteria.**
* Validity: zero violations against Reference D.
* Strict improvement over X6 on at least a third of the 34 coupling gaps,
  pre-registered.
* At least one improvement on independently sampled models.
* A written proof with independent symbolic falsification, analogous to V8/V9.

**Failure handling.** If the prefix oracle closes none of the 34 gaps, report it
as a negative result: the coupling gap is then sequencing-driven, not
prefix-driven. Then analyze the 6 robust gaps for disjunctive or precedence
structure instead.

**Stop criterion.** Stop major mathematical development and write the paper if
*either* of the following holds:
* fewer than 1/3 of the coupling gaps close;
* the gaps close but no historical or external instance moves.

**Expected contribution to the ICAPS long paper.** A strictly stronger,
still-certifiable expected relaxation that uses nonanticipativity explicitly.
It would make the information-specific part of the contribution sharper. Its
historical impact is likely to remain small.

**Explicit low-return warning.** Robust bounds are already tight on 134/140
exact models, and historical lower bounds are saturated. Apart from the targeted
objective above, further broad mathematical development is likely to have low
scientific return.
