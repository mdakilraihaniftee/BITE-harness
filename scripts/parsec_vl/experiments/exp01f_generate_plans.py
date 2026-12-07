#!/usr/bin/env python
"""E1P-F plan preparation: declared candidate manifest -> one agent planning call per candidate
(common prompt, temperature 0) -> eligibility classification -> frozen plan manifest.

    python scripts/parsec_vl/experiments/exp01f_generate_plans.py --split development --cap-per-family 3 \
        --output-dir outputs/parsec_vl/icaps2027-agentic-experiments/_agent_plans/dev-pilot-r1 \
        --estimates-profile <E0 run>/main/E00_system_profile/duration_estimates.json
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from openvlharness.parsec_vl.agentic.agent_plans import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
