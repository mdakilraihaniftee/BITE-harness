#!/usr/bin/env bash
set -euo pipefail
wheel="${1:?Supply the reviewed ARM64 PyCOLMAP 4.2.1 wheel}"
digest="${2:?Supply the reviewed wheel SHA-256}"
[[ "$digest" =~ ^[0-9a-f]{64}$ ]] || { echo 'Expected a SHA-256 digest' >&2; exit 1; }
[[ "${wheel##*/}" =~ ^pycolmap-4\.2\.1-(cp311|cp[0-9]+-abi3).*(linux|manylinux.*)_aarch64\.whl$ ]] ||
    { echo 'Expected a PyCOLMAP 4.2.1 wheel tagged for Linux AArch64 and CPython 3.11' >&2; exit 1; }
printf '%s  %s\n' "$digest" "$wheel" | sha256sum --check --strict -
