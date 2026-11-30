# AbScout — technical / audit view

## 1. Request handling

```
original: Find antibodies to identify T cells in mouse frozen sections by immunofluorescence.
cleaned : Find antibodies to identify T cells in mouse frozen sections by immunofluorescence.
```
Guardrail flags: none.
- NOTICE: Requested species 'mouse' differs from the curated evidence scope 'human'; scores reflect human evidence only.
- NOTICE: Requested sample type 'frozen' differs from the curated evidence scope 'FFPE'; scores reflect FFPE evidence only.
- NOTICE: Requested application 'IF' differs from the curated evidence scope 'IHC'; scores reflect IHC evidence only.
- NOTICE: The requested target is outside the curated evidence set, which currently covers epithelial markers (pan-cytokeratin, CK8/18, EpCAM, E-cadherin) for human FFPE IHC. Rather than stretch that evidence, the result is reported as insufficient evidence. A curator can extend data/ to add new targets.

Status: **insufficient_evidence**

## 2. Configuration in effect

| criterion | weight |
|---|---|
| marker_support | 0.250 |
| application_evidence | 0.300 |
| independent_validation | 0.200 |
| identifiability | 0.150 |
| availability | 0.100 |

min_score=0.35 · metadata_only_discount=0.5 · unverified_field_penalty=0.03 · prefer_ruo=False · terminology=lab

## 3. Marker-level evidence

## 4. Reagent scoring (all candidates)

## 5. Evidence ledger

Each claim below was read from the listed source. Access level distinguishes full text actually read from public metadata.


## 7. Coverage and limitations

- The ranking uses a focused, hand-curated evidence set; absence from it is not evidence against a reagent.
- Live literature (Europe PMC, Human Protein Atlas) is listed as unreviewed leads and never scored until a curator adds it to the evidence set.
- The curated evidence includes no paywalled article full text; independent evidence is from NordiQC EQA reports and registry records.
- EQA pass rates reflect lab protocols and platforms as much as the reagent itself.
- Prices, stock and regional availability were not checked; supplier pages change without notice.
- Curation status: unreviewed (curated 2026-11-23).

## 8. Execution trace

```
{"step": "screen_request", "t_ms": 0, "flags": {}, "refused": false}
{"step": "parse_intent", "t_ms": 0, "target": null, "species": "mouse", "sample": "frozen", "application": "IF", "markers": []}
{"step": "check_integrity", "t_ms": 0, "problems": []}
{"step": "quarantine_sources", "t_ms": 1, "quarantined": []}
{"step": "scope", "t_ms": 1, "result": "no curated markers match the request"}
```

_Research reagent triage only. Not a staining protocol and not a clinical or diagnostic recommendation. Any reagent must be validated in your own lab on your own tissue and platform._
