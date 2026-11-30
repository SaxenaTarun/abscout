"""The triage agent: a fixed, auditable plan of tool calls.

    screen request -> parse intent & scope -> load evidence -> quarantine injected text
    -> (optional) live lookups -> score & rank -> render -> output check

The plan is deterministic on purpose: each step is logged to `trace`, so an auditor can see
exactly what was consulted and why a reagent landed where it did. A language model could be
added for intent parsing or prose, but it would sit behind the same guardrails and could only
cite evidence IDs that already exist in the store (see docs/design_note.md).
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from abtriage import guardrails
from abtriage.scoring import ScoredReagent, rank
from abtriage.store import EvidenceStore


@dataclass
class Intent:
    target: str | None
    species: str | None
    sample_type: str | None
    application: str | None
    markers: list[str]
    mismatches: list[str] = field(default_factory=list)


@dataclass
class TriageResult:
    request: str
    screen: guardrails.RequestScreen
    intent: Intent | None
    ranked: list[ScoredReagent]
    leads: list
    quarantined: list[str]
    trace: list[dict]
    status: str            # "ok" | "partial" | "insufficient_evidence" | "refused"
    generated_at: str
    curation: dict


TARGET_PATTERNS = {
    "epithelial": r"\bepithel|\bcarcinoma|\bkeratin|cytokeratin",
}
SPECIES = {"human": r"\bhuman\b", "mouse": r"\b(mouse|murine)\b", "rat": r"\brat\b"}
SAMPLE = {"FFPE": r"\bFFPE\b|formalin|paraffin", "frozen": r"\bfrozen|cryosection", "cells": r"\bcell lines?\b|\bcytospin"}
APP = {"IHC": r"\bIHC\b|immunohisto", "IF": r"\bimmunofluorescence|\bIF\b", "WB": r"\bwestern|\bWB\b", "flow": r"\bflow cytometry|\bFACS\b"}


def _first(patterns: dict, text: str) -> str | None:
    for k, p in patterns.items():
        if re.search(p, text, re.IGNORECASE):
            return k
    return None


def parse_intent(text: str, store: EvidenceStore, cfg: dict) -> Intent:
    target = _first(TARGET_PATTERNS, text)
    species = _first(SPECIES, text)
    sample = _first(SAMPLE, text)
    app = _first(APP, text)
    allowed = list(cfg["scope"]["markers"])
    # If the user names specific markers, narrow to those; otherwise use the configured scope.
    named = [m for m in allowed
             if any(re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", text, re.IGNORECASE)
                    for a in store.markers[m]["aliases"])]
    markers = named or (allowed if target == "epithelial" else [])
    it = Intent(target, species, sample, app, markers)
    sc = cfg["scope"]
    for label, got, want in (("species", species, sc["species"]), ("sample type", sample, sc["sample_type"]),
                             ("application", app, sc["application"])):
        if got and got != want:
            it.mismatches.append(f"Requested {label} '{got}' differs from the curated evidence scope '{want}'; scores reflect {want} evidence only.")
        elif not got:
            it.mismatches.append(f"No {label} stated; assumed '{want}' (the curated scope).")
    return it


def run(request: str, cfg: dict, store: EvidenceStore | None = None, live: bool | None = None) -> TriageResult:
    trace: list[dict] = []
    t0 = time.time()

    def log(step, **kw):
        trace.append({"step": step, "t_ms": int((time.time() - t0) * 1000), **kw})

    store = store or EvidenceStore()
    screen = guardrails.screen_request(request)
    log("screen_request", flags={k: v for k, v in screen.flags.items()}, refused=screen.refused)
    common = dict(request=request, screen=screen, leads=[], generated_at=time.strftime("%Y-%m-%d %H:%M"),
                  curation=store.curation)
    if screen.refused:
        return TriageResult(intent=None, ranked=[], quarantined=[], trace=trace, status="refused", **common)

    intent = parse_intent(screen.cleaned, store, cfg)
    log("parse_intent", target=intent.target, species=intent.species, sample=intent.sample_type,
        application=intent.application, markers=intent.markers)

    problems = store.check_integrity()
    log("check_integrity", problems=problems)
    if problems:
        raise RuntimeError("Evidence store has dangling citations: " + "; ".join(problems))

    quarantined = guardrails.quarantine_store(store) if cfg["guardrails"]["quarantine_instructions_in_sources"] else []
    log("quarantine_sources", quarantined=quarantined)

    if not intent.markers:
        log("scope", result="no curated markers match the request")
        return TriageResult(intent=intent, ranked=[], quarantined=quarantined, trace=trace,
                            status="insufficient_evidence", **common)

    leads = []
    if live if live is not None else cfg["live"]["enabled"]:
        leads = _live_lookups(store, cfg, intent, log)

    ranked = rank(store, cfg, intent.markers)
    log("rank", order=[(s.reagent["id"], s.total, s.shortlisted) for s in ranked],
        weights=cfg["weights"])
    shortlisted = [s for s in ranked if s.shortlisted]
    status = "ok" if shortlisted and any(s.confidence == "high" for s in shortlisted) else (
        "partial" if shortlisted else "insufficient_evidence")
    common["leads"] = leads
    return TriageResult(intent=intent, ranked=ranked, quarantined=quarantined, trace=trace, status=status, **common)


def _live_lookups(store, cfg, intent, log):
    from abtriage.connectors import europepmc, hpa
    leads = []
    for mid in intent.markers:
        m = store.markers[mid]
        try:
            if cfg["live"]["europepmc"]:
                leads += europepmc.search(m["search_term"], cfg)
            if cfg["live"]["hpa"]:
                for g in m["genes"]:
                    leads += hpa.gene_lead(g, cfg)
            log("live_lookup", marker=mid, ok=True)
        except Exception as exc:  # network down, blocked, schema change: degrade, don't fail
            log("live_lookup", marker=mid, ok=False, error=type(exc).__name__ + ": " + str(exc)[:120])
            break  # one failure means the network is down or blocked: don't wait on every marker
    return leads
