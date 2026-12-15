## Final Manuscript Corrections — Scientific and Technical Consistency

Work inside `/home/ai5377/BITE-harness/icaps_27/`.

Perform a targeted final correction and consistency audit of the complete BICAS-VL manuscript.

**Do not address the page limit at this stage.** Do not shorten sections, remove results, reduce figures or tables, or compress formatting. Preserve the complete scientific content.

### Required tasks

1. **Scientific consistency:** Read the abstract, introduction, problem statement, methodology, results and discussion, conclusion, theoretical justification, and supplementary results. Ensure that the objectives, notation, assumptions, terminology, contributions, and experimental claims are consistent across all sections.

2. **Experimental correctness:** Verify all reported results against the authoritative frozen experimental records and claim-source manifest. Resolve inconsistencies concerning operating points, acquisition-credit definitions, bootstrap seeds, duration calibration, and model context length. Where information is genuinely unavailable, identify it explicitly rather than guessing.

3. **Mathematical consistency:** Check the correspondence between the main methodology, supplementary theorem statements, proof assumptions, and final B9 implementation. Flag any unsupported mathematical claim or missing assumption. Do not describe automated validation as completed human proof review.

4. **Terminology:** Use BICAS-VL consistently as the proposed methodology. Describe the practical agentic system consistently throughout the paper. Clearly distinguish conditional scheduling performance from full autonomous-agent performance.

5. **References:** Verify that all citation keys resolve, including the previously reported missing Sandıkçı et al. reference. Check bibliography metadata, duplicate references, and consistency between cited works and the claims they support.

6. **LaTeX correctness:** Resolve undefined references, duplicate labels, missing figures, unescaped special characters, mathematical environment conflicts, and genuine formatting defects. Ensure that every section, equation, theorem, figure, and table reference resolves correctly in the combined manuscript.

7. **Anonymity:** Remove identifying usernames, absolute paths, institutional details, private repository URLs, and author-identifying metadata from the submission content. Retain scientifically useful hardware specifications and baseline identifiers unless they compromise anonymity.

8. **Compilation:** Preserve the official AAAI 2027 style files without modification. Attempt official pdfLaTeX compilation if available. Otherwise, report the compilation limitation and leave the source ready for Overleaf. Do not present an approximate XeTeX preview as the official compiled manuscript.

9. **Repository cleanliness:** Identify outdated demonstration PDFs, temporary build files, and preview artifacts so they cannot be confused with the final submission.

### Strict restrictions

- Do not shorten the paper.
- Do not change the document's page layout or official formatting.
- Do not separate the supplementary material from the main paper.
- Do not remove scientifically important results.
- Do not run additional experiments.
- Do not modify B9 or any research implementation.
- Do not modify frozen experimental evidence.
- Do not introduce unsupported scientific claims.
- Do not commit or push anything without approval.

### Final deliverable

Provide a concise correction report containing all identified issues, corrections performed, modified files, unresolved scientific questions, and remaining compilation requirements.

Distinguish verified corrections from issues requiring author or advisor approval.

The objective is to produce a scientifically consistent, technically correct, comprehensive manuscript. Page-length optimization will be handled separately after the content is finalized.
