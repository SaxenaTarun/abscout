"""Configuration loading: default TOML + optional site TOML + CLI --set overrides."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

try:  # Python 3.11+
    import tomllib as _toml
except ModuleNotFoundError:  # Python 3.9/3.10 (e.g. macOS system Python): small built-in fallback
    _toml = None


def _mini_toml(text: str) -> dict:
    """Parse the simple TOML subset used by abtriage configs (tables, scalars, string arrays,
    one-line inline tables). Used only when tomllib is unavailable."""
    def val(v: str):
        v = v.strip()
        if v.startswith("{"):
            out = {}
            for part in re.findall(r'(\w+)\s*=\s*("(?:[^"\\]|\\.)*"|[^,}]+)', v):
                out[part[0]] = val(part[1])
            return out
        if v.startswith("[") or v.startswith('"'):
            return json.loads(v)
        if v in ("true", "false"):
            return v == "true"
        try:
            return int(v)
        except ValueError:
            return float(v)

    root: dict = {}
    cur = root
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[([\w.]+)\]$", line)
        if m:
            cur = root
            for part in m.group(1).split("."):
                cur = cur.setdefault(part, {})
            continue
        key, _, rest = line.partition("=")
        # strip trailing comments that are outside quotes/braces
        depth, q, cut = 0, False, len(rest)
        for i, ch in enumerate(rest):
            if ch == '"' and (i == 0 or rest[i - 1] != "\\"):
                q = not q
            elif not q and ch in "[{":
                depth += 1
            elif not q and ch in "]}":
                depth -= 1
            elif not q and depth == 0 and ch == "#":
                cut = i
                break
        cur[key.strip()] = val(rest[:cut])
    return root


def _load_toml(path) -> dict:
    if _toml is not None:
        with open(path, "rb") as fh:
            return _toml.load(fh)
    return _mini_toml(Path(path).read_text(encoding="utf-8"))

PKG_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = PKG_ROOT / "config" / "default.toml"

VALID_TEMPLATES = {"pi", "audit", "json"}


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _parse_scalar(raw: str) -> Any:
    low = raw.lower()
    if low in {"true", "false"}:
        return low == "true"
    for cast in (int, float):
        try:
            return cast(raw)
        except ValueError:
            pass
    return raw


def apply_set(cfg: dict, assignment: str) -> None:
    """Apply a dotted override such as 'weights.availability=0.05'."""
    if "=" not in assignment:
        raise ValueError(f"--set expects key=value, got {assignment!r}")
    key, raw = assignment.split("=", 1)
    parts = key.strip().split(".")
    node = cfg
    for p in parts[:-1]:
        node = node.setdefault(p, {})
    node[parts[-1]] = _parse_scalar(raw.strip())


def load_config(path: str | Path | None = None, sets: list[str] | None = None) -> dict:
    cfg = _load_toml(DEFAULT_CONFIG)
    if path:
        cfg = _deep_merge(cfg, _load_toml(path))
    for s in sets or []:
        apply_set(cfg, s)
    validate(cfg)
    return cfg


def validate(cfg: dict) -> None:
    w = cfg["weights"]
    if any(float(v) < 0 for v in w.values()):
        raise ValueError("weights must be non-negative")
    total = sum(float(v) for v in w.values())
    if total <= 0:
        raise ValueError("at least one weight must be positive")
    cfg["weights"] = {k: float(v) / total for k, v in w.items()}
    if cfg["output"]["template"] not in VALID_TEMPLATES:
        raise ValueError(f"output.template must be one of {sorted(VALID_TEMPLATES)}")
    if cfg["output"]["verbosity"] not in (1, 2, 3):
        raise ValueError("output.verbosity must be 1, 2 or 3")
    if cfg["terminology"]["style"] not in ("lab", "gene"):
        raise ValueError("terminology.style must be 'lab' or 'gene'")


def marker_label(cfg: dict, marker_id: str) -> str:
    labels = cfg["terminology"]["labels"].get(marker_id, {})
    return labels.get(cfg["terminology"]["style"], marker_id)
