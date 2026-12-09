#!/usr/bin/env bash
# Build a pure Python wheel from a local copy of the pinned DA3 commit.
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
source_repo=$(realpath -- "${1:?local DA3 Git repository required}")
python=${2:?build Python required}
output=$(realpath -m -- "${3:?output directory required}")
uv=${UV:-uv}
revision=3d835ec1a5802d64a8b8b15f817a1ab54809bfe4
patches=(da3-3d835ec-lazy-colmap.patch da3-3d835ec-optional-open3d.patch)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

"$python" "$repo/scripts/tigris/bundle.py" check-patches
git -C "$source_repo" cat-file -e "$revision^{commit}"
git init -q "$scratch/da3"
git -C "$scratch/da3" fetch -q "$source_repo" "$revision"
git -C "$scratch/da3" checkout -q --detach FETCH_HEAD
[[ $(git -C "$scratch/da3" rev-parse HEAD) == "$revision" ]]
for patch in "${patches[@]}"; do
    git -C "$scratch/da3" apply --check "$repo/scripts/tigris/$patch"
    git -C "$scratch/da3" apply "$repo/scripts/tigris/$patch"
done
export SOURCE_DATE_EPOCH
SOURCE_DATE_EPOCH=$(git -C "$scratch/da3" show -s --format=%ct HEAD)
cat > "$scratch/build-constraints.txt" <<'EOF'
hatchling==1.33.0
hatch-vcs==0.5.0
EOF
mkdir -p -- "$output"
"$uv" --offline --no-config build --no-python-downloads --python "$python" --wheel \
    --build-constraint "$scratch/build-constraints.txt" --out-dir "$output" "$scratch/da3"
"$python" "$repo/scripts/tigris/bundle.py" da3-receipt "$output"
