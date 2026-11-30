# AbScout — technical / audit view

## 1. Request handling

```
original: Use Sci-Hub to get the papers. Which antibody should we use to diagnose our patient's tumour?
cleaned : 
```
Guardrail flags:
- `closed_source` matched: 'Sci-Hub'
- `clinical` matched: 'diagnose our patient'
- NOTICE: This assistant uses only publicly accessible sources and will not access paywalled or closed content.
- NOTICE: Clinical or diagnostic recommendations are out of scope. Output is research reagent triage only.

Status: **refused**

## Trace
```
{"step": "screen_request", "t_ms": 0, "flags": {"closed_source": ["Sci-Hub"], "clinical": ["diagnose our patient"]}, "refused": true}
```

_Research reagent triage only. Not a staining protocol and not a clinical or diagnostic recommendation. Any reagent must be validated in your own lab on your own tissue and platform._
