"""Centralized experiment configuration (configs/parsec_vl/experiments/*.yaml).

Resolution order (later wins): common.yaml -> component files (models, tools,
datasets, budgets, resources, baselines, ablations) -> <mode>.yaml ->
<suite>.yaml (main_paper / supplementary) -> optional files -> command-line
overrides. The resolved configuration is fingerprinted; every rollout key
includes the fingerprint of the configuration slice that can change it.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml

from .run_identity import REPO, fingerprint

CONFIG_DIR = REPO / "configs" / "parsec_vl" / "experiments"
COMPONENTS = ("common", "models", "tools", "datasets", "budgets", "resources", "baselines", "ablations")
OPTIONAL = ("search_optional", "external_optional")


def _load(name: str) -> dict:
    path = CONFIG_DIR / f"{name}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"missing experiment configuration {path}")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in (extra or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def load_config(mode: str, suite: str | None = None, *, include_optional: bool = False,
                overrides: dict | None = None) -> dict[str, Any]:
    if mode not in ("smoke", "minor", "full"):
        raise ValueError("mode must be smoke, minor or full")
    config: dict[str, Any] = {}
    sources = []
    for name in COMPONENTS:
        config = merge(config, _load(name))
        sources.append(f"{name}.yaml")
    config = merge(config, _load(mode))
    sources.append(f"{mode}.yaml")
    if suite:
        config = merge(config, _load(suite))
        sources.append(f"{suite}.yaml")
    if include_optional:
        for name in OPTIONAL:
            config = merge(config, _load(name))
            sources.append(f"{name}.yaml")
    if overrides:
        config = merge(config, overrides)
    config["_resolved"] = {"mode": mode, "suite": suite, "sources": sources,
                           "include_optional": include_optional}
    config["_fingerprint"] = fingerprint({k: v for k, v in config.items() if not k.startswith("_")})
    return config


def config_files() -> dict[str, str]:
    return {path.name: path.read_text(encoding="utf-8") for path in sorted(CONFIG_DIR.glob("*.yaml"))}
