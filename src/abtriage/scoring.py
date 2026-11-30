"""Transparent, evidence-only scoring. Every sub-score lists the citations it used."""
from __future__ import annotations

from dataclasses import dataclass, field

ACCESS_FACTOR_KEYS = {"full_text_accessed": 1.0, "partial": None, "public_metadata": None}
IDENTITY_FIELDS = ("supplier", "catalog", "clone", "rrid")


@dataclass
class Criterion:
    name: str
    score: float
    weight: float
    citations: list[str] = field(default_factory=list)
    note: str = ""
    missing: bool = False

    @property
    def contribution(self) -> float:
        return self.score * self.weight


@dataclass
class ScoredReagent:
    reagent: dict
    marker: dict
    criteria: list[Criterion]
    penalties: list[tuple[str, float]]
    total: float
    confidence: str
    flags: list[str]
    not_recommended: bool
    shortlisted: bool = False
    exclusion_reason: str = ""


def _access_factor(src, cfg) -> float:
    if src.access_level == "full_text_accessed":
        return 1.0
    return float(cfg["ranking"]["metadata_only_discount"])


def _trusted(refs, store) -> list[str]:
    return [r for r in refs if not store.resolve(r)[1].quarantined]


def score_reagent(reagent: dict, store, cfg: dict) -> ScoredReagent:
    w = cfg["weights"]
    marker = store.markers[reagent["marker"]]
    flags: list[str] = []
    crit: list[Criterion] = []

    # 1. marker support (curated, cited)
    crit.append(Criterion("marker_support", float(marker["support"]), w["marker_support"],
                          list(marker.get("support_sources", [])), marker.get("rationale", "")))

    # 2. application evidence: best product-specific claim, discounted by access level
    best, best_refs, notes = 0.0, [], []
    for ac in reagent.get("application_claims", []):
        src, claim = store.resolve(ac["source"])
        if claim.quarantined:
            flags.append(f"Ignored quarantined claim {claim.ref} ({claim.quarantine_reason}).")
            continue
        val = float(ac["strength"]) * _access_factor(src, cfg)
        if val > best:
            best, best_refs, notes = val, [ac["source"]], [ac.get("note", "")]
    crit.append(Criterion("application_evidence", best, w["application_evidence"], best_refs,
                          "; ".join(n for n in notes if n), missing=not best_refs))

    # 3. independent validation: mean of quantitative EQA metrics (or 0.5 for qualitative)
    vals, refs = [], []
    for ref in reagent.get("independent_validation", []):
        src, claim = store.resolve(ref)
        if claim.quarantined:
            continue
        v = claim.metric if claim.metric is not None else 0.5
        vals.append(v * _access_factor(src, cfg))
        refs.append(ref)
    iv = sum(vals) / len(vals) if vals else 0.0
    crit.append(Criterion("independent_validation", iv, w["independent_validation"], refs,
                          f"{len(refs)} independent source(s)" if refs else "No independent evidence in store.",
                          missing=not refs))

    # 4. identifiability: share of identity fields that are verified
    fields = reagent["fields"]
    present = [f for f in IDENTITY_FIELDS if fields.get(f, {}).get("status") == "verified"
               and _trusted(fields[f].get("sources", []), store)]
    for f in IDENTITY_FIELDS:
        if fields.get(f, {}).get("status") == "verified" and f not in present:
            flags.append(f"{f} was 'verified' only by a quarantined source; treated as unverified.")
    id_refs = sorted({r for f in present for r in _trusted(fields[f].get("sources", []), store)})
    ident = len(present) / len(IDENTITY_FIELDS)
    crit.append(Criterion("identifiability", ident, w["identifiability"], id_refs,
                          f"verified: {', '.join(present) or 'none'}", missing=ident == 0))

    # 5. availability
    av = reagent.get("availability", {})
    av_refs = _trusted(av.get("sources", []), store)
    av_score = {"listed": 1.0, "restricted": 0.6, "unknown": 0.0}.get(av.get("status", "unknown"), 0.0) if av_refs else 0.0
    crit.append(Criterion("availability", av_score, w["availability"], av_refs,
                          av.get("note", ""), missing=av_score == 0))

    # penalties for unverified / conflicting fields (any field, not only identity)
    penalties = []
    per = float(cfg["ranking"]["unverified_field_penalty"])
    for name, f in fields.items():
        if f.get("status") in ("unverified", "conflicting"):
            penalties.append((f"{name} {f['status']}", per))
            if f["status"] == "conflicting":
                flags.append(f"CONFLICT in {name}: {f.get('value')}")
    if cfg["ranking"].get("prefer_ruo") and "IVD" in str(fields.get("regulatory", {}).get("value", "")):
        penalties.append(("IVD product while prefer_ruo=true", 0.05))

    total = max(0.0, sum(c.contribution for c in crit) - sum(p for _, p in penalties))

    negative = [r for r in reagent.get("negative_evidence", []) if not store.resolve(r)[1].quarantined]
    not_rec = bool(negative)
    if not_rec:
        flags.append("Independent evidence advises against this reagent: " + ", ".join(negative))

    missing = [c.name for c in crit if c.missing]
    unverified = sum(1 for f in fields.values() if f.get("status") != "verified")
    if not missing and unverified <= 1:
        confidence = "high"
    elif len(missing) <= 1 and fields.get("catalog", {}).get("status") == "verified":
        confidence = "medium"
    else:
        confidence = "low"

    return ScoredReagent(reagent, marker, crit, penalties, round(total, 3), confidence, flags, not_rec)


def rank(store, cfg: dict, marker_ids: list[str]) -> list[ScoredReagent]:
    scored = [score_reagent(r, store, cfg) for r in store.reagents.values() if r["marker"] in marker_ids]
    scored.sort(key=lambda s: (not s.not_recommended, s.total), reverse=True)
    n = int(cfg["output"]["shortlist_size"])
    count = 0
    for s in scored:
        if s.not_recommended:
            s.exclusion_reason = "independent evidence advises against it"
        elif s.total < float(cfg["ranking"]["min_score"]):
            s.exclusion_reason = f"score {s.total:.3f} below min_score {cfg['ranking']['min_score']}"
        elif count >= n:
            s.exclusion_reason = f"outside shortlist_size={n}"
        else:
            s.shortlisted = True
            count += 1
    return scored
