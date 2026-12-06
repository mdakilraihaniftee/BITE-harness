# Certificate trust boundary (Section 66)

Extracted verbatim from FINAL_CERTIFICATE_SOUNDNESS.md (the authoritative copy); kept here under the suggested name.

## Trust boundary

**Trusted base.** A bug in any of these could invalidate an acceptance:

- Python `fractions.Fraction` arithmetic and the interpreter;
- `CapacityProblem.validate` / `BackboneModel.errors` (model well-formedness, A7);
- `gated_tail_budget_certificate.fingerprint` (model binding);
- `progressive_model.fits` (budget comparison);
- the independent floor recomputation: `capacity_scalar_certificate._floors` and `capacity_expected.floors_of` over
  `capacity_windows.prepare`. FLOOR steps depend on it.

**Not trusted (checked).** The checker re-derives every value, condition and premise kind:

- the producer `capacity_conditioned.Engine`;
- the producer's condition lists, which are removed by `dump`;
- the certificate's claimed values, strictness and core;
- `make_certificate` and cone extraction.

**Shared with the producer.** The checker is written separately from the producer:

- it uses its own `Val`, not the producer's `Aff`;
- it uses its own `distinguishing`, `legal` and `overloaded`.

The floor helpers above are the only shared numerical code. This is a residual independence limitation and must be
stated in the paper.

**Outside the boundary.**

- Original optimality is not established by a certificate. It needs the exact reference plus replay plus the
  strict-below SMT query.
- Scenario-group values (X10) rely on the exact reference. They are not certified by this checker.

## Remaining limitations for the paper

- Soundness is relative to the documented rule set and the two conversions only.
- FLOOR acceptance trusts the independent floor recomputation.
- ENERGETIC and SHAVE steps are point-only.
- Certificates certify necessary conditions, not optimality.
- No human mathematical review has taken place. **Status: HUMAN_REVIEW_PENDING.**
