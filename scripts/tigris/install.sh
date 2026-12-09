#!/usr/bin/env bash
set -euo pipefail
uv="${1:?uv executable required}"
venv="${2:?main environment path required}"
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
shared="$root/../sporc"
sync_flags=()
case "${3:-}" in
    --preflight) sync_flags=(--dry-run --python-platform aarch64-manylinux_2_35) ;;
    "") [[ $(uname -m) == aarch64 ]] || { echo 'TIGRIS setup requires AArch64' >&2; exit 1; } ;;
    *) echo "Usage: $0 UV MAIN_ENV [--preflight]" >&2; exit 1 ;;
esac

da3_url=https://github.com/ByteDance-Seed/Depth-Anything-3.git
da3_revision=3d835ec1a5802d64a8b8b15f817a1ab54809bfe4
da3_requirement="depth-anything-3 @ git+$da3_url@$da3_revision"
patch="$root/da3-3d835ec-lazy-colmap.patch"
patch_sha=bc055cc0c9682a61331f74b4f67330320c872b25d86149b701b97ab337a61eae
printf '%s  %s\n' "$patch_sha" "$patch" | sha256sum --check --strict -
grep -Fxq "$da3_requirement" "$shared/da3.lock.txt" || { echo 'The shared DA3 source pin changed' >&2; exit 1; }

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
services="$venv/parsec-services"
if ((${#sync_flags[@]})); then services="$scratch/parsec-services"; fi
src="$scratch/da3"
git init --quiet "$src"
git -C "$src" fetch --quiet --depth=1 "$da3_url" "$da3_revision"
git -C "$src" checkout --quiet --detach FETCH_HEAD
[[ $(git -C "$src" rev-parse HEAD) == "$da3_revision" ]]
git -C "$src" apply --check "$patch"
git -C "$src" apply "$patch"
"$uv" build "$src" --python "$venv/bin/python" --wheel --out-dir "$scratch/wheels"
da3_wheels=("$scratch"/wheels/depth_anything_3-*-py3-none-any.whl)
[[ ${#da3_wheels[@]} -eq 1 && -f "${da3_wheels[0]}" ]]
wheel_uri=$("$venv/bin/python" -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).as_uri())' "${da3_wheels[0]}")
wheel_sha=$(sha256sum "${da3_wheels[0]}" | cut -d' ' -f1)

# Derive the ARM64 DA3 lock from the existing exact pins and the patched package metadata.
awk -v upstream="$da3_requirement" '$0 != upstream && !/^pycolmap==/' "$shared/da3.lock.txt" > "$scratch/da3.lock.txt"
printf 'depth-anything-3 @ %s#sha256=%s\n' "$wheel_uri" "$wheel_sha" >> "$scratch/da3.lock.txt"

for component in vllm sam3 da3 ortools; do
    target="$services/$component"
    "$uv" venv --python "$venv/bin/python" --allow-existing "$target"
    locks=("$shared/$component.lock.txt")
    indexes=(--extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match)
    case "$component" in
        vllm) locks+=("$root/vllm-cu128.txt") ;;
        da3) locks=("$scratch/da3.lock.txt") ;;
        ortools) indexes=() ;;
    esac
    echo "TIGRIS $component dependency synchronization"
    "$uv" pip sync --strict --python "$target/bin/python" "${sync_flags[@]}" "${indexes[@]}" "${locks[@]}"
    if ((${#sync_flags[@]} == 0)); then
        "$uv" pip check --python "$target/bin/python"
    fi
done
