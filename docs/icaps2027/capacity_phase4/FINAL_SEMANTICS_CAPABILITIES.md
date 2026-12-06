# Machine-readable capability declarations (capacity_semantics.CAPABILITIES)

| feature | propagation_engine | conditioned_checker | cut_converter | expected_relaxation | joint_master | exact_reference | flexible_reference | original_replay |
|---|---|---|---|---|---|---|---|---|
| TIMED dispatch | NECESSARY | NECESSARY | NECESSARY | NECESSARY | NECESSARY | EXACT | EXACT | EXACT |
| LOCAL_COMPLETION_EVENT dispatch | NECESSARY | NECESSARY | NECESSARY | NECESSARY | NECESSARY | EXACT | NECESSARY | EXACT |
| INFORMATION_EVENT dispatch | NECESSARY | NECESSARY | NECESSARY | NECESSARY | NECESSARY | REJECTED | REJECTED | EXACT |
| public releases | REJECTED | REJECTED | REJECTED | UNAUDITED | UNAUDITED | REJECTED | REJECTED | EXACT |
| world-dependent backbone releases | REJECTED | REJECTED | REJECTED | UNAUDITED | UNAUDITED | REJECTED | REJECTED | EXACT |
| zero or negative durations (A7) | REJECTED | REJECTED | REJECTED | REJECTED | REJECTED | REJECTED | REJECTED | REJECTED |
| DEADLINE on non-mandatory identity | NOT_MODELED | REJECTED | REJECTED | - | - | - | - | - |
| EARLIEST/LATEST/ORDER/SEP certificate as master cut | - | - | REJECTED | - | - | - | - | - |
| query-required optional identity (require = acquisition) | - | - | - | - | - | EXACT | - | - |
| required and forbidden same pair | - | - | - | - | - | EXACT | - | - |
| weighted-affine bottleneck + expected charge | - | - | - | - | - | EXACT | - | - |
| lexicographic objective | - | - | - | - | - | EXACT | - | - |
| observable termination / physical drain / host return objectives | NOT_MODELED | NOT_MODELED | NOT_MODELED | NOT_MODELED | NOT_MODELED | NOT_MODELED | NOT_MODELED | NOT_MODELED |
