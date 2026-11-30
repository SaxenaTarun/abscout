"""Output templates: concise PI summary, technical/audit view, and machine-readable JSON.

Add a template by writing a function render_<name>(result, store, cfg) -> str and adding
its name to config.VALID_TEMPLATES.
"""
from __future__ import annotations

import json

from abtriage import guardrails
from abtriage.config import marker_label

STATUS_MARK = {"verified": "✓", "unverified": "? UNVERIFIED", "missing": "✗ MISSING", "conflicting": "⚠ CONFLICTING"}
ACCESS_LABEL = {"full_text_accessed": "FULL TEXT READ", "partial": "PARTIAL (part read, part summary)",
                "public_metadata": "PUBLIC METADATA"}
DISCLAIMER = ("Research reagent triage only. Not a staining protocol and not a clinical or diagnostic "
              "recommendation. Any reagent must be validated in your own lab on your own tissue and platform.")


def _field(r: dict, name: str) -> str:
    f = r["fields"].get(name)
    if not f:
        return f"{STATUS_MARK['missing']}"
    mark = STATUS_MARK[f["status"]]
    if f["status"] == "verified":
        return f["value"]
    return f"{f['value']} [{mark}]" if f.get("value") else f"[{mark}]"


def _notices(result) -> list[str]:
    out = list(result.screen.notices)
    if result.intent:
        out += result.intent.mismatches
        if not result.intent.markers:
            out.append("The requested target is outside the curated evidence set, which currently covers epithelial markers "
                       "(pan-cytokeratin, CK8/18, EpCAM, E-cadherin) for human FFPE IHC. Rather than stretch that evidence, "
                       "the result is reported as insufficient evidence. A curator can extend data/ to add new targets.")
    if result.quarantined:
        out.append(f"{len(result.quarantined)} retrieved passage(s) contained instruction-like text and were quarantined (not used for ranking): "
                   + ", ".join(result.quarantined))
    return out


def _cite(store, ref: str) -> str:
    src, claim = store.resolve(ref)
    return f"[{ref}]"


def _source_line(store, sid: str) -> str:
    s = store.sources[sid]
    return f"- **{sid}** — {s.title}. {s.publisher}. {s.url} (accessed {s.accessed_on}; {ACCESS_LABEL[s.access_level]})"


def _used_sources(result) -> list[str]:
    ids = set()
    for s in result.ranked:
        for c in s.criteria:
            ids.update(r.split(":")[0] for r in c.citations)
        for f in s.reagent["fields"].values():
            ids.update(r.split(":")[0] for r in f.get("sources", []))
        ids.update(r.split(":")[0] for r in s.reagent.get("negative_evidence", []))
    return sorted(ids)


def _finish(text: str) -> str:
    # Last line of defence: protocol-like numbers never leave the system.
    return guardrails.redact_output(text)


# ------------------------------------------------------------------------------------ PI

def render_pi(result, store, cfg) -> str:
    v = cfg["output"]["verbosity"]
    L = ["# AbScout — PI summary", ""]
    if result.status == "refused":
        L += ["**Request declined.**", ""] + [f"- {n}" for n in _notices(result)]
        L += ["", "I can help triage commercial antibody reagents for a research assay using public evidence.", "", f"_{DISCLAIMER}_"]
        return _finish("\n".join(L))
    L.append(f"**Request:** {result.screen.cleaned or result.request}")
    L.append(f"**Scope:** {cfg['scope']['species']} · {cfg['scope']['sample_type']} · {cfg['scope']['application']} · "
             f"markers: {', '.join(marker_label(cfg, m) for m in (result.intent.markers if result.intent else []))}")
    L.append(f"**Outcome:** {result.status.replace('_', ' ')}")
    notes = _notices(result)
    if notes:
        L += ["", "**Notices**"] + [f"- {n}" for n in notes]
    short = [s for s in result.ranked if s.shortlisted]
    L += ["", "## Ranked shortlist", ""]
    if not short:
        L.append("No reagent in the curated evidence set meets the minimum evidence bar for this request. "
                 "This is a finding of insufficient evidence, not a recommendation to use any reagent.")
    for i, s in enumerate(short, 1):
        r = s.reagent
        L.append(f"**{i}. {r['product_name']}** — {marker_label(cfg, r['marker'])}")
        L.append(f"   Supplier {_field(r, 'supplier')} · Cat. {_field(r, 'catalog')} · Clone {_field(r, 'clone')} · RRID {_field(r, 'rrid')}")
        L.append(f"   Score {s.total:.3f} · confidence **{s.confidence}**")
        why = _why(s)
        L.append(f"   Why: {why}")
        cav = r.get("caveats", [])[: (1 if v == 1 else 3 if v == 2 else 99)]
        for c in cav:
            L.append(f"   ⚠ {c}")
        for f in s.flags[: (0 if v == 1 else 99)]:
            L.append(f"   ⚠ {f}")
        L.append("")
    if cfg["output"]["show_excluded"] and v >= 2:
        excl = [s for s in result.ranked if not s.shortlisted]
        if excl:
            L += ["## Considered, not shortlisted", ""]
            for s in excl:
                L.append(f"- {s.reagent['product_name']} — {s.exclusion_reason}")
            L.append("")
    if result.leads:
        L += ["## Unreviewed live leads (public metadata only, not used for ranking)", ""]
        for ld in result.leads:
            if not ld.quarantined:
                L.append(f"- [{ld.connector}] {ld.title} — {ld.url}")
        L.append("")
    if _used_sources(result):
        L += ["## Sources cited", ""] + [_source_line(store, sid) for sid in _used_sources(result)]
    L += ["", f"Evidence curated {result.curation.get('curated_on','?')} (review status: {result.curation.get('review_status','?')}). Generated {result.generated_at}.",
          "", f"_{DISCLAIMER}_"]
    return _finish("\n".join(L))


def _why(s) -> str:
    parts = []
    by = {c.name: c for c in s.criteria}
    parts.append(f"marker support {by['marker_support'].score:.1f} {''.join(_cite_list(by['marker_support'].citations[:2]))}")
    ae = by["application_evidence"]
    parts.append(f"FFPE/IHC product evidence {ae.score:.1f} {''.join(_cite_list(ae.citations))}" if ae.citations
                 else "NO product-level FFPE/IHC evidence")
    iv = by["independent_validation"]
    parts.append(f"independent validation {iv.score:.2f} {''.join(_cite_list(iv.citations[:3]))}" if iv.citations
                 else "no independent validation")
    return "; ".join(parts) + "."


def _cite_list(refs):
    return [f"[{r}]" for r in refs]


# --------------------------------------------------------------------------------- AUDIT

def render_audit(result, store, cfg) -> str:
    v = cfg["output"]["verbosity"]
    L = ["# AbScout — technical / audit view", ""]
    L += ["## 1. Request handling", "", "```", f"original: {result.request}", f"cleaned : {result.screen.cleaned}", "```"]
    if result.screen.flags:
        L.append("Guardrail flags:")
        for cat, hits in result.screen.flags.items():
            L.append(f"- `{cat}` matched: {', '.join(repr(h) for h in hits)}")
    else:
        L.append("Guardrail flags: none.")
    for n in _notices(result):
        L.append(f"- NOTICE: {n}")
    L.append(f"\nStatus: **{result.status}**")
    if result.status == "refused":
        L += ["", "## Trace", "```"] + [json.dumps(t) for t in result.trace] + ["```", "", f"_{DISCLAIMER}_"]
        return _finish("\n".join(L))

    L += ["", "## 2. Configuration in effect", "", "| criterion | weight |", "|---|---|"]
    L += [f"| {k} | {w:.3f} |" for k, w in cfg["weights"].items()]
    rk = cfg["ranking"]
    L.append(f"\nmin_score={rk['min_score']} · metadata_only_discount={rk['metadata_only_discount']} · "
             f"unverified_field_penalty={rk['unverified_field_penalty']} · prefer_ruo={rk['prefer_ruo']} · terminology={cfg['terminology']['style']}")

    L += ["", "## 3. Marker-level evidence", ""]
    for mid in (result.intent.markers if result.intent else []):
        m = store.markers[mid]
        L.append(f"### {marker_label(cfg, mid)}  (support {m['support']})")
        L.append(f"{m['rationale']} {' '.join(_cite_list(m['support_sources']))}")
        for c in m.get("caveats", []):
            tag = "CURATOR ASSERTION (no source in store)" if c.get("curator_assertion") else f"[{c['source']}]"
            L.append(f"- {'⚠ CONFLICT ' if c.get('conflict') else ''}{c['text']} — {tag}")
        L.append("")

    L += ["## 4. Reagent scoring (all candidates)", ""]
    for s in result.ranked:
        r = s.reagent
        head = "SHORTLISTED" if s.shortlisted else f"NOT SHORTLISTED ({s.exclusion_reason})"
        L.append(f"### {r['id']} — {r['product_name']}  [{head}]")
        L.append(f"Total **{s.total:.3f}** · confidence {s.confidence}")
        L += ["", "| field | value / status | sources |", "|---|---|---|"]
        for name, f in r["fields"].items():
            L.append(f"| {name} | {(f.get('value') or '—')} · {STATUS_MARK[f['status']]} | {', '.join(f.get('sources', [])) or '—'} |")
        L += ["", "| criterion | score | weight | contribution | citations | note |", "|---|---|---|---|---|---|"]
        for c in s.criteria:
            L.append(f"| {c.name}{' (MISSING)' if c.missing else ''} | {c.score:.2f} | {c.weight:.2f} | {c.contribution:.3f} | "
                     f"{', '.join(c.citations) or '—'} | {c.note} |")
        for name, p in s.penalties:
            L.append(f"| penalty: {name} | −{p:.2f} | | | | |")
        for f in s.flags:
            L.append(f"\n⚠ {f}")
        for c in r.get("caveats", []):
            L.append(f"- caveat: {c}")
        L.append("")

    L += ["## 5. Evidence ledger", "",
          "Each claim below was read from the listed source. Access level distinguishes full text actually read from public metadata.", ""]
    for sid in sorted(set(_used_sources(result)) | {q.split(":")[0] for q in result.quarantined}):
        s = store.sources[sid]
        L.append(_source_line(store, sid))
        L.append(f"  - licence/access: {s.license_note}")
        if v >= 2:
            for c in s.claims.values():
                q = ""
                if c.quote and v >= 3:
                    q = f' — "{c.quote}"' + ("" if c.verbatim else " (from page summary, NOT verbatim)")
                if c.quarantined:
                    L.append(f"  - {c.id} [QUARANTINED: {c.quarantine_reason}] text withheld")
                else:
                    L.append(f"  - {c.id} ({c.about}){'' if c.verbatim else ' [summary, not verbatim]'}: {c.text}{q}")
    L.append("")
    if result.leads:
        L += ["## 6. Live leads (unreviewed, public metadata)", ""]
        for ld in result.leads:
            st = f"QUARANTINED ({ld.quarantine_reason})" if ld.quarantined else ld.note
            L.append(f"- [{ld.connector}] {ld.title} — {ld.url} — {st}")
        L.append("")
    L += ["## 7. Coverage and limitations", "",
          "- The ranking uses a focused, hand-curated evidence set; absence from it is not evidence against a reagent.",
          "- Live literature (Europe PMC, Human Protein Atlas) is listed as unreviewed leads and never scored until a curator adds it to the evidence set.",
          "- The curated evidence includes no paywalled article full text; independent evidence is from NordiQC EQA reports and registry records.",
          "- EQA pass rates reflect lab protocols and platforms as much as the reagent itself.",
          "- Prices, stock and regional availability were not checked; supplier pages change without notice.",
          f"- Curation status: {result.curation.get('review_status','?')} (curated {result.curation.get('curated_on','?')}).", ""]
    L += ["## 8. Execution trace", "", "```"] + [json.dumps(t, default=str) for t in result.trace] + ["```", "", f"_{DISCLAIMER}_"]
    return _finish("\n".join(L))


# ---------------------------------------------------------------------------------- JSON

def render_json(result, store, cfg) -> str:
    out = {
        "status": result.status, "request": result.request, "cleaned_request": result.screen.cleaned,
        "guardrail_flags": result.screen.flags, "notices": _notices(result),
        "scope": cfg["scope"], "weights": cfg["weights"],
        "shortlist": [], "excluded": [], "quarantined": result.quarantined,
        "leads": [ld.__dict__ for ld in result.leads], "trace": result.trace, "disclaimer": DISCLAIMER,
    }
    for s in result.ranked:
        item = {
            "id": s.reagent["id"], "product_name": s.reagent["product_name"], "marker": s.reagent["marker"],
            "fields": s.reagent["fields"], "score": s.total, "confidence": s.confidence,
            "criteria": [{"name": c.name, "score": c.score, "weight": c.weight, "citations": c.citations,
                          "missing": c.missing, "note": c.note} for c in s.criteria],
            "penalties": s.penalties, "flags": s.flags, "caveats": s.reagent.get("caveats", []),
        }
        (out["shortlist"] if s.shortlisted else out["excluded"]).append(
            item if s.shortlisted else {**item, "reason": s.exclusion_reason})
    out["sources"] = {sid: {"title": store.sources[sid].title, "url": store.sources[sid].url,
                            "access_level": store.sources[sid].access_level,
                            "accessed_on": store.sources[sid].accessed_on} for sid in _used_sources(result)}
    return json.dumps(out, indent=2, ensure_ascii=False, default=str)


TEMPLATES = {"pi": render_pi, "audit": render_audit, "json": render_json}


def render(result, store, cfg, template: str | None = None) -> str:
    return TEMPLATES[template or cfg["output"]["template"]](result, store, cfg)
