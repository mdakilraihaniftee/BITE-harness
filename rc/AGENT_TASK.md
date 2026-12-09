# RIT deployment prompts

Run development checks where the source is maintained. Review and publish changes with the repository owner. The operator runs the cluster commands on SPORC and TIGRIS.

## Prompt A — port a new repository

```text
Port this repository for SPORC (Linux x86_64) and TIGRIS (Linux aarch64) using
the generic rc-kit v5. Whether it needs GPUs: [yes / no / determine].
Use the existing science or application logic. Review Git, current working
dependencies and the existing environment. Work without root or containers.
Record the working environment without replacing it.

Copy the generic rc/ files and configure project.env. Use pyproject.toml and
uv.lock and prefer one lock with platform markers. Choose Python, package
indexes and accelerator runtimes from this project's tested requirements.
Keep native tools in extra_setup, track ENV_INPUTS, and configure runtime
library paths and architecture-specific build caches in cluster_env. Keep
compatible model weights and input datasets shared. Preserve any privacy or
path-isolation behavior in the application and keep cluster outputs separate.

Set SUPPORTED_TARGETS to the ones the project can install. Identify blockers
for both targets and how to resolve them. Configure resources, CHECK_IMPORTS,
and GPU_CHECK/CHECK_CMD. Prepare CPU, smoke and normal commands appropriate to
this project. A GPU check must fail when the requested devices are unavailable.
Describe resumability, input validation, exact outputs and data retrieval.

Run CPU and static tests. Report dependency resolution and local imports for
each applicable target. Give command blocks for SPORC and TIGRIS, including
current partition, node architecture and NVIDIA driver checks when relevant.
Identify any actual installation or execution the operator still needs to do.
Leave the diff for review before committing or publishing.
```

## Prompt B — fix a failed RIT deployment

```text
Diagnose the attached rc/status.sh or rc/wait.sh output. Identify the target,
commit, failure stage, expected Slurm resources and relevant dependency state.
Reproduce the problem with local CPU or static checks where possible. Fix it in
the project or generic kit as appropriate. Preserve working environments and
run rc/preflight.sh. Use --smoke locally only if authorized for that project.
Report any effect on both SPORC and TIGRIS, including exact commands for the
next check or smoke and which cluster must execute it. Leave the fix for review.

[paste complete log]
```

## Prompt C — upgrade an existing repository's kit

```text
Upgrade the generic rc/ scripts and AGENT_TASK.md from the installed rc-kit
while preserving our rc/project.env. Review new configuration options and add
only the ones this project uses. Keep the existing dependency lock and project
commands unless a separate project fix requires a change. Run shell checks,
local CPU checks and rc/preflight.sh. Verify resource and dependency settings
for both SPORC and TIGRIS. Give the operator the exact upgrade and verification
sequence, including draining any old pending or running jobs on both clusters
before moving an existing shared checkout from v4. Leave the diff for review.
```
