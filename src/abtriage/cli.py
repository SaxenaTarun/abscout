"""Command-line entry point.

    python -m abtriage "Find promising antibodies for epithelial cells in human FFPE IHC"
    python -m abtriage --template audit --verbosity 3 "..."
    python -m abtriage --config config/site_example_pathology_core.toml "..."
    python -m abtriage --set weights.availability=0.3 --set terminology.style=gene "..."
"""
from __future__ import annotations

import argparse
import sys

from abtriage import agent, render
from abtriage.config import load_config
from abtriage.store import EvidenceStore

EXAMPLE = ("Find promising commercial antibody reagents for identifying epithelial cells in human "
           "formalin-fixed, paraffin-embedded (FFPE) tissue by immunohistochemistry. Prefer well-supported "
           "markers, application-specific evidence, and readily obtainable reagents. Return a ranked shortlist with caveats.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="abtriage", description="Triage commercial antibody reagents from public evidence.")
    ap.add_argument("request", nargs="?", help="the scientist's request (default: the example request)")
    ap.add_argument("--config", help="site TOML config to merge over config/default.toml")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="override one config key")
    ap.add_argument("--template", choices=sorted(render.TEMPLATES), help="output template")
    ap.add_argument("--verbosity", type=int, choices=(1, 2, 3))
    ap.add_argument("--live", action="store_true", help="also query public APIs (Europe PMC, HPA) for unreviewed leads")
    ap.add_argument("--out", help="write output to this file instead of stdout")
    ap.add_argument("--check", action="store_true", help="validate the evidence store and exit")
    a = ap.parse_args(argv)

    sets = list(a.set)
    if a.template:
        sets.append(f"output.template={a.template}")
    if a.verbosity:
        sets.append(f"output.verbosity={a.verbosity}")
    cfg = load_config(a.config, sets)
    store = EvidenceStore()

    if a.check:
        probs = store.check_integrity()
        print("evidence store OK" if not probs else "\n".join(probs))
        print(f"{len(store.sources)} sources, {sum(len(s.claims) for s in store.sources.values())} claims, "
              f"{len(store.markers)} markers, {len(store.reagents)} reagents")
        return 1 if probs else 0

    req = a.request or EXAMPLE
    result = agent.run(req, cfg, store=store, live=a.live or None)
    text = render.render(result, store, cfg)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"wrote {a.out} ({result.status})", file=sys.stderr)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
