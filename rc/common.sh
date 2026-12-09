# shellcheck shell=bash
# shellcheck disable=SC2034   # variables are used by the scripts that source this file
# rc/common.sh — sourced by the other rc scripts. Do not run or source it by hand.
# Works out which cluster you are on and where every file lives, so no
# script ever needs a hand-edited path.

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
REPO="$(basename "$PROJECT_ROOT")"
BASE="$(dirname "$PROJECT_ROOT")"          # e.g. /shared/rc/defake/agentic_security
RUNDIR="$PROJECT_ROOT/logs/.running"       # job markers, visible from both clusters

rc_die()  { echo "rc: ERROR: $*" >&2; exit 1; }
rc_info() { echo "rc: $*" >&2; }

# ---------- defaults (override any of these in rc/project.env) ----------
RC_ACCOUNT=${RC_ACCOUNT:-defake}
PREP_CMD=""; SMOKE_CMD=""; FULL_CMD=""
CHECK_IMPORTS=""
SUPPORTED_TARGETS="sporc tigris"
ENV_INPUTS=()
ENV_FINGERPRINT=""
CHECK_CMD=""
GPU_CHECK=auto
PREFLIGHT_ALLOW_SDIST=""
GPU_TYPE_SPORC=a100; GPU_TYPE_TIGRIS=gh200
PLATFORM_SPORC=x86_64-manylinux_2_28; PLATFORM_TIGRIS=aarch64-manylinux_2_28
RESULT_GLOB="results/*"
CPUS=4; MEM=32G; GPUS=1
TIME_CHECK=00:15:00; TIME_PREP=02:00:00; TIME_SMOKE=00:30:00; TIME_FULL=1-00:00:00
NEEDS_SECRETS=0
PARTITION_SPORC=sporc-gpu; CPU_PARTITION_SPORC=sporc
PARTITION_TIGRIS=tigris;   CPU_PARTITION_TIGRIS=tigris
cluster_env() { :; }
extra_setup() { :; }    # non-Python tools (Node CLIs etc.), run by rc/setup.sh

if [[ -f "$PROJECT_ROOT/rc/project.env" ]]; then
  # shellcheck source=/dev/null
  source "$PROJECT_ROOT/rc/project.env"
fi
# Per-submit override, e.g. a CPU-only plan step:  RC_GPUS=0 rc/submit.sh "python plan.py"
[[ -n "${RC_GPUS:-}" ]] && GPUS="$RC_GPUS"

# ---------- which cluster? (login and compute nodes share an arch) ----------
case "${RC_CLUSTER:-$(uname -m)}" in
  sporc|x86_64)
    CLUSTER=sporc;  PARTITION=$PARTITION_SPORC;  CPU_PARTITION=$CPU_PARTITION_SPORC
    GPU_TYPE=$GPU_TYPE_SPORC;  UV_DEFAULT="$HOME/.local/bin/uv" ;;
  tigris|aarch64)
    CLUSTER=tigris; PARTITION=$PARTITION_TIGRIS; CPU_PARTITION=$CPU_PARTITION_TIGRIS
    GPU_TYPE=$GPU_TYPE_TIGRIS; UV_DEFAULT="$HOME/.local/uv-tigris/uv" ;;
  *) rc_die "unknown cluster/arch '${RC_CLUSTER:-$(uname -m)}' (set RC_CLUSTER=sporc|tigris)" ;;
esac
case "$CLUSTER" in sporc) TARGET_ARCH=x86_64 ;; tigris) TARGET_ARCH=aarch64 ;; esac
PARTITION=${RC_PARTITION:-$PARTITION}
CPU_PARTITION=${RC_PARTITION:-$CPU_PARTITION}
GPU_TYPE=${RC_GPU_TYPE-$GPU_TYPE}
CPUS=${RC_CPUS:-$CPUS}
MEM=${RC_MEM:-$MEM}
[[ "$GPUS" =~ ^(0|[1-9][0-9]*)$ ]] || rc_die "GPUS must be a nonnegative integer"
for target in $SUPPORTED_TARGETS; do
  [[ "$target" == sporc || "$target" == tigris ]] || rc_die "unknown deployment target: $target"
done

# ---------- locations ----------
# $HOME is shared by both clusters, so the uv binary and each venv are per-architecture.
UV="${RC_UV:-$UV_DEFAULT}"
VENV="${RC_ENV_ROOT:-$HOME/venvs}/${REPO}-${CLUSTER}"
HF_ROOT="${RC_HF_CACHE:-$BASE/.cache/huggingface}"   # shared by all projects: download a model once

export UV_PROJECT_ENVIRONMENT="$VENV"                # uv sync installs into this venv, not ./.venv
export UV_CACHE_DIR="${RC_UV_CACHE:-$BASE/.uv-cache/$CLUSTER}"
export UV_LINK_MODE=copy                             # cache and venv are on different filesystems
export UV_PYTHON_PREFERENCE="${RC_UV_PYTHON_PREFERENCE:-only-managed}"             # never pick up system/Spack python by accident
export HF_HUB_CACHE="$HF_ROOT/hub"                   # (HF_HOME stays default, so your token stays private)
export HF_DATASETS_CACHE="$HF_ROOT/datasets"
export HF_XET_CACHE="$HF_ROOT/xet"
export TORCH_HOME="${RC_TORCH_CACHE:-$BASE/.cache/torch}"
export RC_NATIVE_CACHE="${RC_NATIVE_CACHE_ROOT:-$BASE/.cache/native}/$REPO/$CLUSTER"
export TOKENIZERS_PARALLELISM=false
export PYTHONNOUSERSITE=1                            # ignore ~/.local/lib/python* (wrong arch half the time)
export PROJECT_ROOT REPO CLUSTER

rc_supported() { [[ " $SUPPORTED_TARGETS " == *" $1 "* ]]; }

rc_require_target() {
  rc_supported "$CLUSTER" || rc_die "$CLUSTER is blocked by this project's SUPPORTED_TARGETS; see its deployment documentation"
  [[ "$(uname -m)" == "$TARGET_ARCH" ]] || rc_die "$CLUSTER needs $TARGET_ARCH, found $(uname -m)"
}

# ENV_INPUTS lists additional checkout-relative or absolute setup inputs.
# Hash setup function bodies and an explicit value for settings read by hooks.
rc_lock_sha() (
  set -euo pipefail
  cd "$PROJECT_ROOT"
  {
    printf '%s\n' "rc-env-v5:$TARGET_ARCH" "$ENV_FINGERPRINT"
    declare -f extra_setup rc_install_node
    sha256sum uv.lock pyproject.toml || return 1
    for file in .python-version uv.toml; do
      if [[ -f "$file" ]]; then sha256sum "$file" || return 1; fi
    done
    printf '%s\n' "${UV_PYTHON_PREFERENCE}"
    if ((${#ENV_INPUTS[@]})); then sha256sum -- "${ENV_INPUTS[@]}" || return 1; fi
  } | sha256sum | cut -d' ' -f1
)

rc_sanitize() {
  local entry clean= old_venv=${VIRTUAL_ENV:-} old_conda=${CONDA_PREFIX:-}
  local -a path_entries
  IFS=: read -ra path_entries <<< "$PATH"
  for entry in "${path_entries[@]}"; do
    [[ -n "$entry" && "$entry" != "$VENV/bin" ]] || continue
    [[ -z "$old_venv" || "$entry" != "$old_venv/bin" ]] || continue
    [[ -z "$old_conda" || "$entry" != "$old_conda/bin" ]] || continue
    clean="${clean:+$clean:}$entry"
  done
  export PATH="$clean"
  unset PYTHONHOME PYTHONPATH PYTHONUSERBASE LD_LIBRARY_PATH LD_PRELOAD LIBRARY_PATH CPATH
  unset C_INCLUDE_PATH CPLUS_INCLUDE_PATH PKG_CONFIG_PATH CMAKE_PREFIX_PATH VIRTUAL_ENV CONDA_PREFIX
}

# Install an official Node.js build for this cluster's arch inside the venv dir
# (so SPORC and TIGRIS each get their own). Use it from extra_setup() in project.env,
# then 'npm install -g ...' puts CLIs in $VENV/node/bin, which rc_activate puts on PATH.
rc_install_node() {
  local ver="${1:?usage: rc_install_node 22.12.0}" arch dir="$VENV/node"
  case "$(uname -m)" in x86_64) arch=x64 ;; aarch64) arch=arm64 ;; *) rc_die "no node build for $(uname -m)" ;; esac
  if [[ -x "$dir/bin/node" && "$("$dir/bin/node" --version)" == "v$ver" ]]; then
    rc_info "node v$ver already installed"
  else
    rc_info "installing node v$ver ($arch) into $dir"
    local staging
    staging=$(mktemp -d "$VENV/.node.XXXXXX")
    curl -fsSL "https://nodejs.org/dist/v$ver/node-v$ver-linux-$arch.tar.xz" | tar -xJ -C "$staging" --strip-components=1
    "$staging/bin/node" --version
    if [[ -e "$dir" ]]; then mv "$dir" "$staging.previous"; fi
    mv "$staging" "$dir"
    rm -rf -- "$staging.previous"
  fi
  export PATH="$dir/bin:$PATH"
}

rc_ensure_uv() {
  if [[ ! -x "$UV" ]]; then
    rc_info "uv not found at $UV — installing it for $CLUSTER"
    curl -LsSf https://astral.sh/uv/install.sh \
      | env UV_INSTALL_DIR="$(dirname "$UV")" UV_NO_MODIFY_PATH=1 sh
  fi
}

rc_env_current() {
  local wanted
  wanted=$(rc_lock_sha) || rc_die "could not read environment fingerprint inputs"
  [[ -x "$VENV/bin/python" && -f "$VENV/.rc_lock_sha" &&
    "$(cat "$VENV/.rc_lock_sha")" == "$wanted" &&
    "$(cat "$VENV.rc-owner" 2>/dev/null)" == "$PROJECT_ROOT" ]]
}

rc_require_env() {
  rc_require_target
  rc_env_current || rc_die "environment missing, stale or owned by another checkout; run rc/setup.sh on $CLUSTER"
}

rc_activate() {
  rc_require_env
  rc_sanitize
  export VIRTUAL_ENV="$VENV"
  export PATH="$VENV/bin:$PATH"
  if [[ -d "$VENV/node/bin" ]]; then export PATH="$VENV/node/bin:$PATH"; fi
  mkdir -p "$RC_NATIVE_CACHE"
  cluster_env
}

# The shared checkout lock serializes submission, code pull and environment setup.
rc_checkout_lock() {
  mkdir -p "$RUNDIR"
  exec {RC_CHECKOUT_FD}>"$RUNDIR/.lock"
  flock -n "$RC_CHECKOUT_FD" || rc_die "another rc operation is using this checkout"
}

rc_queue() {
  local rows
  # Query the user's queue and filter locally. A job that left the queue should
  # return no rows, even when Slurm would reject squeue -j for a finished ID.
  rows=$(squeue --local --all --me -h -o '%i|%T') || return 1
  awk -F'|' -v job="$1" '$1 == job { print $2 }' <<< "$rows"
}

rc_accounting() {
  local rows
  rows=$(sacct --local -n -X -P -j "$1" -o JobIDRaw,State%40,ExitCode) || return 1
  awk -F'|' -v job="$1" '$1 == job { line=$2 "|" $3; count++ } END { if (count == 1) print line }' <<< "$rows"
}

rc_terminal() {
  case "${1%%[ +]*}" in
    COMPLETED|FAILED|CANCELLED|TIMEOUT|OUT_OF_MEMORY|NODE_FAIL|BOOT_FAIL|DEADLINE|PREEMPTED|REVOKED) return 0 ;;
    *) return 1 ;;
  esac
}

rc_guard_jobs() {
  local m marker job state accounting busy=()
  for m in "$RUNDIR"/*; do
    [[ -e "$m" ]] || continue
    marker=${m##*/}
    job=${marker#*_}
    if [[ "$marker" == "${CLUSTER}_"* && "$job" =~ ^[0-9]+$ && -O "$m" ]] &&
      state=$(rc_queue "$job" 2>/dev/null) && [[ -z "$state" ]] &&
      accounting=$(rc_accounting "$job" 2>/dev/null) && rc_terminal "${accounting%%|*}"; then
      rm -- "$m"
    else
      busy+=("$marker")
    fi
  done
  ((${#busy[@]} == 0)) || rc_die "checkout has active or unverified jobs: ${busy[*]}; confirm their state on the submitting cluster"
}

rc_imports() {
  CHECK_IMPORTS="$CHECK_IMPORTS" "$1" - <<'PYTHON'
import importlib
import os
import platform
import sys

print(f"Python {sys.version.split()[0]} | {platform.machine()}")
for name in os.environ["CHECK_IMPORTS"].split():
    importlib.import_module(name)
    print(f"import {name}: OK")
PYTHON
}

rc_gpu_check() {
  RC_EXPECTED_GPUS="$1" RC_GPU_CHECK="$GPU_CHECK" CHECK_IMPORTS="$CHECK_IMPORTS" python - <<'PYTHON'
import ctypes
import importlib.util
import os

expected = int(os.environ["RC_EXPECTED_GPUS"])
mode = os.environ["RC_GPU_CHECK"]
if mode not in {"auto", "torch", "custom"}:
    raise SystemExit(f"Unknown GPU_CHECK {mode!r}")
use_torch = mode == "torch" or (
    mode == "auto" and importlib.util.find_spec("torch") is not None
)
if use_torch:
    import torch

    count = torch.cuda.device_count()
    if not torch.cuda.is_available() or count != expected:
        raise SystemExit(f"Expected {expected} CUDA devices, found {count} (torch {torch.__version__})")
    print(f"torch {torch.__version__}, CUDA {torch.version.cuda}, kernels {torch.cuda.get_arch_list()}")
    for index in range(count):
        device = f"cuda:{index}"
        matrix = torch.ones((64, 64), device=device)
        if (matrix @ matrix).sum().item() != 64 ** 3:
            raise SystemExit(f"CUDA matmul gave an unexpected result on {device}")
        torch.cuda.synchronize(index)
        props = torch.cuda.get_device_properties(index)
        print(f"{device}: {props.name} sm_{props.major}{props.minor}, CUDA matmul OK")
else:
    cuda = ctypes.CDLL("libcuda.so.1")
    count = ctypes.c_int()
    if cuda.cuInit(0) or cuda.cuDeviceGetCount(ctypes.byref(count)):
        raise SystemExit("CUDA driver could not enumerate GPUs")
    if count.value != expected:
        raise SystemExit(f"Expected {expected} CUDA devices, found {count.value}")
    print(f"CUDA driver verified {count.value} visible devices")
PYTHON
}
