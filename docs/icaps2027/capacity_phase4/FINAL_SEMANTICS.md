# Cumulative execution-semantics ledger (Section 42)

This is the authoritative mapping from semantic feature to the theorem, implementation, checker and reference that
support it. The machine-readable capability declarations are in `capacity_semantics.CAPABILITIES`, rendered in
`FINAL_SEMANTICS_CAPABILITIES.md`.

Unsupported inputs are rejected explicitly. They never silently enter a stronger theorem.

| Feature | Theorem support | Implementation | Checker | Exact reference |
|---|---|---|---|---|
| Timed dispatch | NF, T1, LA, MB (exact, capacity-free); C2, T3.1–T3.8 (necessary, finite capacity) | normalform_model, tree_deadline, capacity_conditioned | yes | EXACT (REQUIRED_UNION, or ALL_LEGAL when required) |
| Strict local-completion dispatch | necessary deductions (LOCAL policies are TIMED policies) | engine | yes (NECESSARY) | EXACT with ALL_LEGAL (C-3) |
| Information-event dispatch | necessary deductions only (Outcome B, C-17) | engine | yes (NECESSARY) | REJECTED (UNSUPPORTED) |
| Observation-before-dispatch equality | T1, T3.4 strictness; equality permits a world-specific launch | engine strict flags | `holds`, strict premises | yes |
| Timing and survival observations | T3.2: the difference is observed at s + min(p_w, p_v) | SEP_BASE | yes | simulated |
| Mandatory observations (backbone) | NF, T3.2 | backbone | yes | yes |
| Optional informative observations | outside scope (A2) | rejected | rejected | rejected |
| Noninformative optional operations | NF guard-safe omission; T3.4 forcing | FORCE | yes | yes (ALL_LEGAL when needed) |
| Physical releases | T1 floors; RELEASE | yes | yes | yes |
| Observable (public) releases | progressive NF N4 only | rejected by engine and checker | rejected | rejected |
| Hidden world-dependent releases | outside scope (A4) | rejected | rejected | rejected |
| Guards | NF omission; GUARD rule (non-speculative) | yes | yes | yes |
| Artifact availability and adoption | NF; ADOPTION rule | yes | yes | yes |
| Evidence-ready completion T_w | the objective; DEADLINE only on M_w (C-13) | yes | yes | yes |
| Observable termination | not modeled by the capacity engine | — | — | — |
| Physical drain (all launched work finishes) | not modeled; optional work may continue past T_w | — | — | — |
| Host-return objectives | not modeled; would need its own stopping analysis and its own deadline rule | — | — | — |

## Interface distinctions for INFORMATION_EVENT (Outcome B)

- **Supported necessary-bound calculation.** Engine, checker, converter and master. Every INFORMATION_EVENT policy is
  a TIMED policy of the same model, so the facts remain valid.
- **Supported exact original reference.** None; it is rejected.
- **Supported original-policy construction.** None. The original replay (`normalform_model.validate_policy`) still
  checks INFORMATION_EVENT legality.
- **Unsupported execution semantics.** Information-event optimality claims.

## Distinctions kept explicit (Section 19)

- **Required evidence.** M_w bounds T_w.
- **Speculative execution.** An optional identity may start before the disproof and run past T_w.
- **Observable termination, resource drain and host return.** None is modeled. No DEADLINE-style rule is derived for
  them.
