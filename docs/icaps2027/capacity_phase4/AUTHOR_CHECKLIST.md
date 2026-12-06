# Author checklist (before the ICAPS-27 deadlines)

Deadlines: abstract **Dec 7 2026**, full paper **Dec 14 2026**, both 23:59 UTC−12 (verified on the CFP page, 2026-12-05).

**Nothing below has been done by the automated process unless marked [done-automated].** Items that require authors cannot be completed by automation.

## Scientific
- [ ] Human mathematical review of NF, T1, LA, MB, C2, T3.2, T3.4 and T3.8 (`HUMAN_PROOF_REVIEW_PACKET.md`, est. 10–14 h). Record the outcome in `HUMAN_REVIEW_STATUS.md`.
- [ ] Read Colvin & Maravelias (2008, 2010) in full. Revise the novelty wording if they state an equivalent separation or forcing property.
- [ ] Choose the abstract variant (`ABSTRACT_DRAFTS.md`). Keep the two-regime distinction in the abstract, the introduction and the conclusion.
- [ ] Confirm that every number in the paper appears in `R4/FINAL_CLAIMS.json` [done-automated: claim numbers bound to the freeze; audit group H].
- [ ] Keep every prohibited claim out of the paper (`PUBLICATION_CLAIM_REGISTER.md`, prohibitions).

## Format and policy
- [ ] Download the official AAAI-27 Author Kit and compile `latex/main.tex` with it. Not done here: no LaTeX engine is installed, so the draft was never compiled.
- [ ] Fit 8 pages plus references; page 9 may contain only references and the optional ethics statement.
- [ ] Double-blind:
  - no names, affiliations or acknowledgments that identify the authors;
  - self-citations in the third person;
  - anonymized supplementary material ≤ 100 MB [done-automated: `anonymous-review.zip`, anonymity scan in `delivery/anonymity_scan.json`].
- [ ] Verify every citation (`BIBLIOGRAPHY.md`).
- [ ] No hidden text or prompts aimed at AI tools (CFP).
- [ ] Report hardware, OS, time/memory limits, software versions and non-default parameters (`R4/environment.json`, `R4/preregistration.json`).
- [ ] Declare the long-paper category and the track (main or "Planning Under a Different Name") in EasyChair.
- [ ] At least one author qualified for, and willing to serve on, the PC or Senior PC (reciprocal reviewing).
- [ ] Co-author approval of the final text and the author list. Neither has been sought or recorded by the automated process, and none may be assumed.

## Submission
- [ ] The human authors submit the abstract by Dec 7 and the paper and supplement by Dec 14. The automated process has submitted nothing and will not submit anything.
