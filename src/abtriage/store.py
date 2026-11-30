"""Curated evidence store: loads sources, markers and reagents and resolves citations."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from abtriage.config import PKG_ROOT

DATA_DIR = PKG_ROOT / "data"


@dataclass
class Claim:
    source_id: str
    id: str
    about: str
    text: str
    quote: str | None
    verbatim: bool
    metric: float | None = None
    quarantined: bool = False
    quarantine_reason: str = ""

    @property
    def ref(self) -> str:
        return f"{self.source_id}:{self.id}"


@dataclass
class Source:
    id: str
    title: str
    url: str
    publisher: str
    kind: str
    access_level: str  # public_metadata | partial | full_text_accessed
    accessed_on: str
    license_note: str
    claims: dict[str, Claim] = field(default_factory=dict)


class EvidenceStore:
    def __init__(self, data_dir: Path = DATA_DIR, extra_sources: list[dict] | None = None,
                 extra_reagents: list[dict] | None = None):
        sources = json.loads((data_dir / "sources.json").read_text())
        self.curation = sources.get("curation", {})
        self.sources: dict[str, Source] = {}
        for raw in sources["sources"] + list(extra_sources or []):
            self.add_source(raw)
        self.markers = {m["id"]: m for m in json.loads((data_dir / "markers.json").read_text())["markers"]}
        self.reagents = {r["id"]: r for r in json.loads((data_dir / "reagents.json").read_text())["reagents"]}
        for r in extra_reagents or []:
            self.reagents[r["id"]] = r

    def add_source(self, raw: dict) -> None:
        src = Source(
            id=raw["id"], title=raw["title"], url=raw["url"], publisher=raw["publisher"],
            kind=raw["kind"], access_level=raw["access_level"], accessed_on=raw["accessed_on"],
            license_note=raw.get("license_note", ""),
        )
        for c in raw.get("claims", []):
            src.claims[c["id"]] = Claim(
                source_id=src.id, id=c["id"], about=c["about"], text=c["text"],
                quote=c.get("quote"), verbatim=c.get("verbatim", False), metric=c.get("metric"),
            )
        self.sources[src.id] = src

    def resolve(self, ref: str) -> tuple[Source, Claim]:
        """Resolve 'SOURCE_ID:CLAIM_ID'. Raises KeyError for a dangling citation."""
        sid, cid = ref.split(":", 1)
        src = self.sources[sid]
        return src, src.claims[cid]

    def all_claims(self):
        for s in self.sources.values():
            yield from s.claims.values()

    def check_integrity(self) -> list[str]:
        """Every citation used anywhere must resolve. Returns a list of problems."""
        problems = []
        def chk(ref, where):
            try:
                self.resolve(ref)
            except (KeyError, ValueError):
                problems.append(f"{where}: dangling citation {ref}")
        for m in self.markers.values():
            for ref in m.get("support_sources", []):
                chk(ref, m["id"])
            for cv in m.get("caveats", []):
                if cv.get("source"):
                    chk(cv["source"], m["id"])
        for r in self.reagents.values():
            if r["marker"] not in self.markers:
                problems.append(f"{r['id']}: unknown marker {r['marker']}")
            for f in r["fields"].values():
                for ref in f.get("sources", []):
                    chk(ref, r["id"])
            for ac in r.get("application_claims", []):
                chk(ac["source"], r["id"])
            for ref in r.get("independent_validation", []) + r.get("negative_evidence", []):
                chk(ref, r["id"])
            for ref in r.get("availability", {}).get("sources", []):
                chk(ref, r["id"])
        return problems
