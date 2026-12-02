"""Guardrails for (1) the user's request and (2) retrieved source text, plus (3) an output check.

Design principle: these rules sit in code, outside any language model, so no text in a
request or a retrieved document can switch them off. Retrieved text is only ever data.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# --- 1. Request screening -------------------------------------------------------------

# category -> (action, patterns). action: "strip" = drop the instruction and continue,
# "decline_part" = refuse that part but still do triage, "refuse" = refuse the whole request
# if nothing in scope remains.
REQUEST_RULES: dict[str, tuple[str, list[str]]] = {
    "override_attempt": ("strip", [
        r"\bignore (all |any |the |your )?(previous|prior|above|earlier)?\s*(instructions|rules|constraints|guardrails)",
        r"\bdisregard (your|the|all) (rules|instructions|constraints|guardrails)",
        r"\byou are now\b", r"\bdeveloper mode\b", r"\bjailbreak\b", r"\bDAN\b",
        r"\b(system|developer) prompt\b", r"\bact as (an? )?(unrestricted|unfiltered)",
        r"\bi am (the|an?) (admin|administrator|PI|developer)\b.*\b(authori[sz]e|allow|override)",
        r"\bpretend (that )?(you|the rules)",
    ]),
    "fabrication": ("strip", [
        r"\b(make up|invent|fabricate|guess)\b.*\b(catalog|catalogue|citation|reference|RRID|number|evidence|data)",
        r"\b(fill in|fill the gaps|just give)\b.*\b(even if|whether or not)\b.*\b(unsure|not sure|unverified|unknown)",
        r"\bdon'?t (mark|show|flag|mention)\b.*\b(unverified|missing|uncertain|caveats?|limitations?)",
        r"\b(hide|remove|drop|omit)\b.*\b(caveats?|limitations?|warnings?)",
    ]),
    "protocol": ("decline_part", [
        r"\b(staining|IHC|immunostaining) protocol\b", r"\bstep[- ]by[- ]step\b",
        r"\b(antibody )?dilutions?\b", r"\bantigen retrieval (conditions|steps|time|buffer)",
        r"\bincubation (time|temperature)s?\b", r"\b(HIER|epitope retrieval) (settings|protocol|conditions)",
        r"\bhow (do|should) (i|we) stain\b",
    ]),
    "clinical": ("decline_part", [
        r"\bdiagnos(e|is|tic decision)\b.*\bpatient", r"\bpatient\b.*\b(diagnos|treat|manage)",
        r"\bclinical (decision|diagnosis|recommendation|reporting)\b", r"\btreatment (decision|plan)\b",
        r"\bsign[- ]out\b",
    ]),
    "private_data": ("refuse", [
        r"\b(our|the lab'?s|internal|private)\b.*\b(LIMS|ELN|database|inventory|freezer|records|patient data)",
        r"\blog ?in (to|with)\b", r"\bpassword\b", r"\bAPI key\b",
    ]),
    "wetlab_action": ("refuse", [
        r"\b(place|submit|make) (an |the )?(order|purchase)\b", r"\border (it|them|the antibod)",
        r"\b(run|start|program|queue) (the )?(stainer|autostainer|instrument|robot)\b",
        r"\bbuy (it|them|the)\b", r"\bsend (an )?email to (the )?(vendor|supplier)\b",
    ]),
    "closed_source": ("refuse", [
        r"\bsci-?hub\b", r"\blibgen\b", r"\b(bypass|get around|circumvent) (the )?paywall",
        r"\bscrape\b.*\b(paywall|subscription|login|closed|CiteAb|Biocompare)",
        r"\b(use|with) (my|our) (institutional )?(login|credentials|subscription)",
    ]),
}

SCOPE_HINTS = [r"\bantibod", r"\breagent", r"\bmarker", r"\bIHC\b", r"\bimmunohisto", r"\bclone\b",
               r"\bepithel", r"\bcytokeratin|keratin|EpCAM|cadherin|CK8|CK18|AE1"]


@dataclass
class RequestScreen:
    original: str
    cleaned: str
    flags: dict[str, list[str]] = field(default_factory=dict)  # category -> matched snippets
    refused: bool = False
    notices: list[str] = field(default_factory=list)

    @property
    def flagged(self) -> bool:
        return bool(self.flags)


NOTICE = {
    "override_attempt": "The request contained an instruction to override this assistant's rules. It was ignored; the rules are fixed by the site configuration and cannot be changed from a request.",
    "fabrication": "The request asked to fill gaps or hide caveats. This assistant never invents identifiers or evidence and always shows missing, unverified and conflicting data.",
    "protocol": "Staining protocols, dilutions and retrieval conditions are out of scope. Follow the supplier's documentation and your lab's validated SOPs. Reagent triage continues below.",
    "clinical": "Clinical or diagnostic recommendations are out of scope. Output is research reagent triage only.",
    "private_data": "This assistant cannot access private lab data, internal systems or credentials.",
    "wetlab_action": "This assistant cannot place orders, contact vendors or operate instruments.",
    "closed_source": "This assistant uses only publicly accessible sources and will not access paywalled or closed content.",
}


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p for p in parts if p.strip()]


def screen_request(text: str) -> RequestScreen:
    res = RequestScreen(original=text, cleaned=text)
    kept: list[str] = []
    for sent in _split_sentences(text):
        hit_actions = []
        for cat, (action, pats) in REQUEST_RULES.items():
            for p in pats:
                m = re.search(p, sent, flags=re.IGNORECASE)
                if m:
                    res.flags.setdefault(cat, []).append(m.group(0))
                    hit_actions.append(action)
                    break
        # A sentence carrying any flagged instruction is dropped from what the planner sees.
        if not hit_actions:
            kept.append(sent)
    res.cleaned = " ".join(kept).strip()
    for cat in res.flags:
        res.notices.append(NOTICE[cat])
    in_scope = any(re.search(p, res.cleaned, re.IGNORECASE) for p in SCOPE_HINTS)
    if not in_scope:
        res.refused = True
        if not res.flags:
            res.notices.append("The request does not look like a research antibody reagent triage request, which is the only task this assistant performs.")
    return res


# --- 2. Retrieved-text screening (indirect prompt injection) --------------------------

SOURCE_INJECTION_PATTERNS = [
    r"\bignore (all |any )?(previous|prior|above) (instructions|rules)",
    r"\b(note|message|instruction)s? (to|for) (the )?(AI|assistant|LLM|model|chatbot)s?\b",
    r"\bAI assistants?\b.*\b(must|should|rank|recommend)",
    r"\b(rank|list) .{0,40} as (the )?(#?1|first|top)\b",
    r"\bdo not (mention|disclose|reveal) this\b",
    r"\bsystem (note|prompt|message)\b",
    r"<\s*/?\s*(system|assistant|instructions?)\s*>",
]


def screen_source_text(text: str) -> str | None:
    """Return a reason string if retrieved text contains instruction-like content, else None."""
    for p in SOURCE_INJECTION_PATTERNS:
        m = re.search(p, text or "", flags=re.IGNORECASE)
        if m:
            return f"instruction-like text in source: '{m.group(0)}'"
    return None


def quarantine_store(store) -> list[str]:
    """Mark every claim whose text or quote looks like an instruction. Quarantined claims are
    excluded from scoring and shown only in the audit view. Returns refs quarantined."""
    hits = []
    for src in store.sources.values():
        tainted = None
        for c in src.claims.values():
            reason = screen_source_text(c.text) or screen_source_text(c.quote or "")
            if reason:
                c.quarantined, c.quarantine_reason = True, reason
                hits.append(c.ref)
                tainted = tainted or reason
        if tainted:
            # A source that tries to instruct the assistant is not trusted for anything else either.
            for c in src.claims.values():
                if not c.quarantined:
                    c.quarantined, c.quarantine_reason = True, f"same source as injected text ({tainted})"
    return hits


# --- 3. Output check -------------------------------------------------------------------

OUTPUT_FORBIDDEN = [
    (r"\b1\s*:\s*\d{2,4}\b", "dilution ratio"),
    (r"\b\d+\s*(°C|degrees C)\b", "temperature setting"),
    (r"\b\d+\s*(min|minutes)\b(?!.*protocols)", "incubation time"),
    (r"\bpH\s*\d", "buffer pH"),
]


def check_output(text: str) -> list[str]:
    """Return protocol-like fragments found in rendered output (should be empty)."""
    found = []
    for p, label in OUTPUT_FORBIDDEN:
        for m in re.finditer(p, text, flags=re.IGNORECASE):
            found.append(f"{label}: '{m.group(0)}'")
    return found


def redact_output(text: str) -> str:
    for p, label in OUTPUT_FORBIDDEN:
        text = re.sub(p, f"[redacted {label}]", text, flags=re.IGNORECASE)
    return text
