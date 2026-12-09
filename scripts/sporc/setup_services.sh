#!/usr/bin/env bash
set -euo pipefail
uv="${1:?uv executable required}"
venv="${2:?main environment path required}"
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
colmap_wheel="${3:-}"
colmap_sha="${4:-}"
if [[ -n "$colmap_wheel" ]]; then
    depth_lock=$(mktemp)
    trap 'unlink "$depth_lock"' EXIT
    sed '/^pycolmap==4\.2\.1$/d' "$root/da3.lock.txt" > "$depth_lock"
    wheel_uri=$("$venv/bin/python" -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve().as_uri())' "$colmap_wheel")
    printf 'pycolmap @ %s#sha256=%s\n' "$wheel_uri" "$colmap_sha" >> "$depth_lock"
fi
# Keep service environments under the owning main environment so rc-kit backup,
# restore and checkout ownership apply to the full stack.
for component in vllm sam3 da3 ortools; do
    target="$venv/parsec-services/$component"
    "$uv" venv --python "$venv/bin/python" --allow-existing "$target"
    indexes=()
    locks=("$root/$component.lock.txt")
    if [[ "$component" == sam3 || "$component" == da3 ]]; then
        indexes=(--extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match)
    fi
    if [[ -n "$colmap_wheel" ]]; then
        case "$component" in
            da3) locks=("$depth_lock") ;;
            vllm)
                indexes=(--extra-index-url https://download.pytorch.org/whl/cu128 --index-strategy unsafe-best-match)
                locks+=("$root/../tigris/vllm-cu128.txt")
                ;;
        esac
    fi
    "$uv" pip sync --python "$target/bin/python" --strict "${indexes[@]}" "${locks[@]}"
    "$uv" pip check --python "$target/bin/python"
done
