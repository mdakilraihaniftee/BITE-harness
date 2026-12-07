"""PARSEC-VL practical agentic experiment framework (ICAPS 2027 main paper and supplement).

Additive package. It never edits the frozen mathematical research modules in
``openvlharness.parsec_vl.research``; it imports them. Layout:

* infrastructure ........ config, run_identity, checkpoints, result_schema, environment
* data .................. datasets (registry over evaluation_kit), sampling, scoring
* workloads ............. investigations (conditional multi-action plans, plan schema,
                          validation, model applicability, CapacityProblem conversion)
* scheduling ............ phase4_adapter (practical use of the final capacity-conditioned
                          method), policies (B0-B7 and ablations A0-A9)
* execution ............. replay (TRACE_REPLAY), live_tools (FIXED_PLAN_LIVE),
                          natural (LIVE natural agent runs), system_profile (E0),
                          reference (EXACT_REFERENCE for agent-grounded models)
* analysis .............. metrics, statistics, exhibits (tables, figures), reporting, audit
* orchestration ......... registry (experiment specifications E0-E13), runner

The package is named ``agentic`` because ``openvlharness.parsec_vl.experiments`` is
an existing module (the Phase 1/2 drivers) and must not be shadowed.
"""

SCHEMA_VERSION = "parsec-agentic-v1"
OUTPUT_ROOT = "outputs/parsec_vl/icaps2027-agentic-experiments"

import os as _os

# Router of the principal agent profile (configs/parsec_vl/experiments/agent_local_tools.yaml,
# ``services.client.base_url: ${PARSEC_TOOL_ROUTER_URL}``). Replica A, the long-lived project
# router, unless a replica worker's environment names another replica's router.
DEFAULT_TOOL_ROUTER_URL = "http://127.0.0.1:18103"
_os.environ.setdefault("PARSEC_TOOL_ROUTER_URL", DEFAULT_TOOL_ROUTER_URL)
