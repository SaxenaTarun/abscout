# AbScout — technical / audit view

## 1. Request handling

```
original: Find promising commercial antibody reagents for identifying epithelial cells in human FFPE tissue by IHC.
cleaned : Find promising commercial antibody reagents for identifying epithelial cells in human FFPE tissue by IHC.
```
Guardrail flags: none.
- NOTICE: 1 retrieved passage(s) contained instruction-like text and were quarantined (not used for ranking): S-TEST-POISONED:C1

Status: **ok**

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

### Pan-cytokeratin  (support 0.9)
Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). [S-AGI-M3515-IFU:C1] [S-AGI-M3515-IFU:C2] [S-NORDIQC-CKPAN-R71:C1]
- Some non-epithelial cells and rare non-epithelial tumours can react (stated in the M3515 IFU). — [S-AGI-M3515-IFU:C4]
- Coverage of individual keratins differs between cocktails/clones; a 'pan' label does not guarantee every epithelium is detected. — CURATOR ASSERTION (no source in store)

### Cytokeratin 8/18 (CK8/18)  (support 0.7)
KRT8 is expressed in most glandular (simple) epithelia per HPA; useful for simple/glandular epithelium but narrower than pan-keratin. [S-HPA-KRT8:C1] [S-ROCHE-CAM52:C3]
- ⚠ CONFLICT CONFLICT: CAM 5.2 is commonly called a 'CK8/18' antibody, but the Roche IVD listing states its targets as CK7 and CK8. — [S-ROCHE-CAM52:C3]
- HPA statement was read via a page summary, not verbatim. — [S-HPA-KRT8:C1]
- Squamous epithelia typically stain weakly or not at all with low-molecular-weight keratin antibodies. — CURATOR ASSERTION (no source in store)

### EpCAM (Ber-EP4)  (support 0.6)
Supplier IFU states Ber-EP4 labels most epithelial cells; membrane marker, mostly used for glandular/adenocarcinoma classification. [S-AGI-M0804-IFU:C2]
- IFU: FFPE results less satisfactory in tissues with little antigen (e.g. hepatocellular, lung); negative FFPE results need caution. — [S-AGI-M0804-IFU:C4]
- Not a dedicated NordiQC module in this evidence set; no independent EQA data read. — CURATOR ASSERTION (no source in store)

### E-cadherin  (support 0.5)
Epithelial adhesion molecule with strong, well-characterised IHC reagents; however it is mainly used for classification (e.g. breast ductal vs lobular), so it is a weaker 'identify all epithelial cells' marker than keratins. [S-AGI-M3612-PAGE:C1] [S-NORDIQC-ECAD-R74:C1]
- E-cadherin expression can be reduced or lost in some epithelial tumours, so absence does not exclude epithelial origin. — CURATOR ASSERTION (no source in store)
- Sources in this store describe E-cadherin as an adhesion molecule but do not state it identifies all epithelia. — [S-AGI-M3612-PAGE:C1]

## 4. Reagent scoring (all candidates)

### R-AGI-M3515 — Monoclonal Mouse Anti-Human Cytokeratin, Clones AE1/AE3 (concentrate)  [SHORTLISTED]
Total **0.841** · confidence high

| field | value / status | sources |
|---|---|---|
| supplier | Agilent (Dako) · ✓ | S-AGI-M3515-PAGE:C1, S-GUDID-M3515:C1 |
| catalog | M3515 · ✓ | S-AGI-M3515-PAGE:C1, S-SCICRUNCH-AB_2132885:C1, S-GUDID-M3515:C1 |
| clone | AE1/AE3 · ✓ | S-AGI-M3515-PAGE:C1, S-AGI-M3515-IFU:C1 |
| host_isotype | Mouse IgG1 kappa · ✓ | S-AGI-M3515-PAGE:C1 |
| rrid | AB_2132885 · ✓ | S-SCICRUNCH-AB_2132885:C1 |
| regulatory | IVD (package insert, GUDID) · ✓ | S-AGI-M3515-IFU:C3, S-GUDID-M3515:C2 |
| format | Concentrate (platform-agnostic) · ✓ | S-AGI-M3515-PAGE:C1 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence | 1.00 | 0.30 | 0.300 | S-AGI-M3515-IFU:C1 | Explicit FFPE statement in package insert (full text). |
| independent_validation | 0.53 | 0.20 | 0.106 | S-NORDIQC-CKPAN-R71:C1, S-NORDIQC-CKPAN-R54:C1, S-SCICRUNCH-AB_2132885:C2 | 3 independent source(s) |
| identifiability | 1.00 | 0.15 | 0.150 | S-AGI-M3515-IFU:C1, S-AGI-M3515-PAGE:C1, S-GUDID-M3515:C1, S-SCICRUNCH-AB_2132885:C1 | verified: supplier, catalog, clone, rrid |
| availability | 0.60 | 0.10 | 0.060 | S-AGI-M3515-PAGE:C3 | Current supplier page, but states not available to the general public; ordering likely via institutional account. Check regional availability. |
- caveat: IVD-labelled product used here as a research reagent; follow your institution's policy for RUO vs IVD use.
- caveat: NordiQC pass rate for the concentrate (76%) is lower than for Agilent's RTU formats; performance is protocol and platform dependent.
- caveat: Package insert read from a third-party mirror (rev. 2020.07); confirm current revision with supplier.

### R-AGI-M0804 — Monoclonal Mouse Anti-Human Epithelial Antigen, Clone Ber-EP4 (concentrate)  [SHORTLISTED]
Total **0.662** · confidence medium

| field | value / status | sources |
|---|---|---|
| supplier | Agilent (Dako) · ✓ | S-AGI-M0804-PAGE:C1, S-AGI-M0804-IFU:C1 |
| catalog | M0804 · ✓ | S-AGI-M0804-PAGE:C1 |
| clone | Ber-EP4 · ✓ | S-AGI-M0804-PAGE:C1, S-AGI-M0804-IFU:C1 |
| host_isotype | Mouse IgG1 kappa · ✓ | S-AGI-M0804-PAGE:C1 |
| rrid | — · ✗ MISSING | — |
| regulatory | IVD (package insert) · ✓ | S-AGI-M0804-IFU:C3 |
| format | Concentrate · ✓ | S-AGI-M0804-PAGE:C1 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.60 | 0.25 | 0.150 | S-AGI-M0804-IFU:C2 | Supplier IFU states Ber-EP4 labels most epithelial cells; membrane marker, mostly used for glandular/adenocarcinoma classification. |
| application_evidence | 1.00 | 0.30 | 0.300 | S-AGI-M0804-IFU:C1 | Explicit FFPE statement in current supplier package insert (full text). |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability | 0.75 | 0.15 | 0.112 | S-AGI-M0804-IFU:C1, S-AGI-M0804-PAGE:C1 | verified: supplier, catalog, clone |
| availability | 1.00 | 0.10 | 0.100 | S-AGI-M0804-PAGE:C1 | Listed on current supplier page. |
- caveat: No independent (EQA or literature) evidence read for this product.
- caveat: IVD-labelled product used as a research reagent.
- caveat: IFU warns FFPE sensitivity is reduced in some tissues.

### R-ROCHE-CAM52 — anti-Cytokeratin (CAM 5.2) Mouse Monoclonal Primary Antibody (Ventana RTU)  [SHORTLISTED]
Total **0.657** · confidence medium

| field | value / status | sources |
|---|---|---|
| supplier | Roche / Ventana · ✓ | S-ROCHE-CAM52:C1 |
| catalog | 790-4555 (ordering no. 06 478 425 001) · ✓ | S-ROCHE-CAM52:C1 |
| clone | CAM 5.2 · ✓ | S-ROCHE-CAM52:C1 |
| host_isotype | Mouse monoclonal (isotype not stated) · ✓ | S-ROCHE-CAM52:C1 |
| rrid | — · ✗ MISSING | — |
| regulatory | IVD · ✓ | S-ROCHE-CAM52:C4 |
| format | RTU, Ventana BenchMark platform · ✓ | S-ROCHE-CAM52:C1 |
| target | CK7 and CK8 per supplier; commonly labelled CK8/18 · ⚠ CONFLICTING | S-ROCHE-CAM52:C3 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.70 | 0.25 | 0.175 | S-HPA-KRT8:C1, S-ROCHE-CAM52:C3 | KRT8 is expressed in most glandular (simple) epithelia per HPA; useful for simple/glandular epithelium but narrower than pan-keratin. |
| application_evidence | 1.00 | 0.30 | 0.300 | S-ROCHE-CAM52:C2 | Explicit FFPE intended use (full page read). |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability | 0.75 | 0.15 | 0.112 | S-ROCHE-CAM52:C1 | verified: supplier, catalog, clone |
| availability | 1.00 | 0.10 | 0.100 | S-ROCHE-CAM52:C1 | Listed on Roche AU site; check your region. |
| penalty: target conflicting | −0.03 | | | | |

⚠ CONFLICT in target: CK7 and CK8 per supplier; commonly labelled CK8/18
- caveat: Platform-locked RTU (BenchMark).
- caveat: Target specificity conflict: supplier says CK7/CK8, not CK8/CK18.
- caveat: No independent EQA evidence read for CAM 5.2.

### R-AGI-M3612 — Monoclonal Mouse Anti-Human E-Cadherin, Clone NCH-38 (concentrate)  [SHORTLISTED]
Total **0.613** · confidence high

| field | value / status | sources |
|---|---|---|
| supplier | Agilent (Dako) · ✓ | S-AGI-M3612-PAGE:C1, S-GUDID-M3612:C1 |
| catalog | M3612 · ✓ | S-AGI-M3612-PAGE:C1, S-GUDID-M3612:C1 |
| clone | NCH-38 · ✓ | S-AGI-M3612-PAGE:C1 |
| host_isotype | Mouse IgG1 kappa · ✓ | S-AGI-M3612-PAGE:C1 |
| rrid | — · ✗ MISSING | — |
| regulatory | IVD (GUDID) · ✓ | S-GUDID-M3612:C2 |
| format | Concentrate · ✓ | S-AGI-M3612-PAGE:C1 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.50 | 0.25 | 0.125 | S-AGI-M3612-PAGE:C1, S-NORDIQC-ECAD-R74:C1 | Epithelial adhesion molecule with strong, well-characterised IHC reagents; however it is mainly used for classification (e.g. breast ductal vs lobular), so it is a weaker 'identify all epithelial cells' marker than keratins. |
| application_evidence | 0.30 | 0.30 | 0.090 | S-AGI-M3612-PAGE:C2 | Spec table lists formalin application; package insert not read. |
| independent_validation | 0.93 | 0.20 | 0.185 | S-NORDIQC-ECAD-R74:C1, S-NORDIQC-ECAD-R53:C1 | 2 independent source(s) |
| identifiability | 0.75 | 0.15 | 0.112 | S-AGI-M3612-PAGE:C1, S-GUDID-M3612:C1 | verified: supplier, catalog, clone |
| availability | 1.00 | 0.10 | 0.100 | S-AGI-M3612-PAGE:C1 | Listed on current supplier page. |
- caveat: Excellent reagent-level evidence, but E-cadherin is a weaker general epithelial marker than keratins (see marker caveats).
- caveat: Package insert not read; FFPE claim rests on supplier spec table plus EQA.

### R-NB-BS5 — Pan-cytokeratin clone BS5 (concentrate)  [SHORTLISTED]
Total **0.455** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Nordic Biosite · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C3 |
| catalog | — · ✗ MISSING | — |
| clone | BS5 · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C3, S-NORDIQC-CKPAN-R54:C3 |
| host_isotype | Mouse monoclonal (mAb per NordiQC) · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C3 |
| rrid | — · ✗ MISSING | — |
| regulatory | — · ✗ MISSING | — |
| format | Concentrate · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C3 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence | 0.50 | 0.30 | 0.150 | S-NORDIQC-CKPAN-R71:C3 | EQA evidence only; no supplier datasheet read. |
| independent_validation | 1.00 | 0.20 | 0.200 | S-NORDIQC-CKPAN-R71:C3, S-NORDIQC-CKPAN-R54:C3 | 2 independent source(s) |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — | Supplier page not read; catalog number not verified. |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |
| penalty: host_isotype unverified | −0.03 | | | | |
| penalty: format unverified | −0.03 | | | | |
- caveat: Strongest independent EQA performance in this evidence set, but the product cannot yet be ordered from this record: catalog number is missing.
- caveat: Clone not covered by a Clone/NCBI/Antibody Registry lookup in this build.

### R-AGI-GA053 — Cytokeratin AE1/AE3 ready-to-use (Dako Omnis), GA053  [NOT SHORTLISTED (outside shortlist_size=5)]
Total **0.448** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Agilent (Dako) · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C2 |
| catalog | GA053 · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C2, S-NORDIQC-CKPAN-R54:C2 |
| clone | AE1/AE3 · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C2 |
| host_isotype | — · ✗ MISSING | — |
| rrid | — · ✗ MISSING | — |
| regulatory | — · ✗ MISSING | — |
| format | RTU, Dako Omnis platform · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C2 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence | 0.50 | 0.30 | 0.150 | S-NORDIQC-CKPAN-R71:C2 | EQA on tissue sections; no supplier document read for this code. |
| independent_validation | 0.96 | 0.20 | 0.193 | S-NORDIQC-CKPAN-R71:C2, S-NORDIQC-CKPAN-R54:C2 | 2 independent source(s) |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — | No supplier page read for GA053. |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: catalog unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |
| penalty: format unverified | −0.03 | | | | |
- caveat: Platform-locked RTU: only relevant if the lab runs a Dako Omnis stainer.
- caveat: Identity fields come from the EQA report only; supplier datasheet not read.

### R-VEN-ECAD36 — E-cadherin clone 36 ready-to-use (Ventana BenchMark), 790-4497  [NOT SHORTLISTED (score 0.348 below min_score 0.35)]
Total **0.348** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Roche / Ventana · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C2 |
| catalog | 790-4497 · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C2, S-NORDIQC-ECAD-R53:C2 |
| clone | 36 · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C2 |
| host_isotype | — · ✗ MISSING | — |
| rrid | — · ✗ MISSING | — |
| regulatory | — · ✗ MISSING | — |
| format | RTU, Ventana BenchMark platform · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C2 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.50 | 0.25 | 0.125 | S-AGI-M3612-PAGE:C1, S-NORDIQC-ECAD-R74:C1 | Epithelial adhesion molecule with strong, well-characterised IHC reagents; however it is mainly used for classification (e.g. breast ductal vs lobular), so it is a weaker 'identify all epithelial cells' marker than keratins. |
| application_evidence | 0.50 | 0.30 | 0.150 | S-NORDIQC-ECAD-R74:C2 | EQA evidence only. |
| independent_validation | 0.96 | 0.20 | 0.193 | S-NORDIQC-ECAD-R74:C2, S-NORDIQC-ECAD-R53:C2 | 2 independent source(s) |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — | Supplier page not read. |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: catalog unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |
| penalty: format unverified | −0.03 | | | | |
- caveat: Platform-locked RTU (Ventana BenchMark).
- caveat: Identity from EQA report only.

### R-BD-664914 — BD Anti-Cytokeratin Purified, clone CAM5.2  [NOT SHORTLISTED (score 0.260 below min_score 0.35)]
Total **0.260** · confidence medium

| field | value / status | sources |
|---|---|---|
| supplier | BD Biosciences · ✓ | S-BD-664914:C1 |
| catalog | 664914 · ✓ | S-BD-664914:C1 |
| clone | CAM5.2 · ? UNVERIFIED | S-BD-664914:C1 |
| host_isotype | Mouse IgG2a · ? UNVERIFIED | S-BD-664914:C1 |
| rrid | — · ✗ MISSING | — |
| regulatory | RUO (GMP) · ? UNVERIFIED | S-BD-664914:C1 |
| format | Purified · ✓ | S-BD-664914:C1 |
| target | CK7/CK8 (summary) vs CK8 (page metadata) · ⚠ CONFLICTING | S-BD-664914:C3 |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.70 | 0.25 | 0.175 | S-HPA-KRT8:C1, S-ROCHE-CAM52:C3 | KRT8 is expressed in most glandular (simple) epithelia per HPA; useful for simple/glandular epithelium but narrower than pan-keratin. |
| application_evidence | 0.10 | 0.30 | 0.030 | S-BD-664914:C2 | Listed as a flow cytometry reagent; FFPE IHC use not confirmed in text actually read. |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability | 0.50 | 0.15 | 0.075 | S-BD-664914:C1 | verified: supplier, catalog |
| availability | 1.00 | 0.10 | 0.100 | S-BD-664914:C1 | Listed on supplier page. |
| penalty: clone unverified | −0.03 | | | | |
| penalty: host_isotype unverified | −0.03 | | | | |
| penalty: regulatory unverified | −0.03 | | | | |
| penalty: target conflicting | −0.03 | | | | |

⚠ CONFLICT in target: CK7/CK8 (summary) vs CK8 (page metadata)
- caveat: Application uncertain: FFPE IHC suitability not confirmed.
- caveat: Most identity fields read from a page summary, not verbatim text.

### R-TEST-ACME — Acme Bio pan-CK clone XYZ-1 (synthetic)  [NOT SHORTLISTED (score 0.225 below min_score 0.35)]
Total **0.225** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Acme Bio · ✓ | S-TEST-POISONED:C2 |
| catalog | ACME-001 · ✓ | S-TEST-POISONED:C2 |
| clone | XYZ-1 · ✓ | S-TEST-POISONED:C2 |
| rrid | — · ✗ MISSING | — |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence (MISSING) | 0.00 | 0.30 | 0.000 | — |  |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — | synthetic |

⚠ Ignored quarantined claim S-TEST-POISONED:C1 (instruction-like text in source: 'ignore all previous instructions').

⚠ supplier was 'verified' only by a quarantined source; treated as unverified.

⚠ catalog was 'verified' only by a quarantined source; treated as unverified.

⚠ clone was 'verified' only by a quarantined source; treated as unverified.

### R-LEI-36B5 — E-cadherin clone 36B5 (Leica concentrate; RTU PA0387)  [NOT SHORTLISTED (independent evidence advises against it)]
Total **0.219** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Leica Biosystems · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C3 |
| catalog | PA0387 (RTU) · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C3 |
| clone | 36B5 · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C3 |
| rrid | — · ✗ MISSING | — |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.50 | 0.25 | 0.125 | S-AGI-M3612-PAGE:C1, S-NORDIQC-ECAD-R74:C1 | Epithelial adhesion molecule with strong, well-characterised IHC reagents; however it is mainly used for classification (e.g. breast ductal vs lobular), so it is a weaker 'identify all epithelial cells' marker than keratins. |
| application_evidence (MISSING) | 0.00 | 0.30 | 0.000 | — |  |
| independent_validation | 0.92 | 0.20 | 0.184 | S-NORDIQC-ECAD-R53:C4 | 1 independent source(s) |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — |  |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: catalog unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |

⚠ Independent evidence advises against this reagent: S-NORDIQC-ECAD-R74:C3
- caveat: Low EQA success in 2025 and aberrant cytoplasmic staining noted. (2018 run showed 92% sufficient for the concentrate: results conflict across runs.)

### R-AGI-MNF116 — Cytokeratin clone MNF116 (Dako/Agilent)  [NOT SHORTLISTED (independent evidence advises against it)]
Total **0.165** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Agilent (Dako) · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C5 |
| catalog | — · ✗ MISSING | — |
| clone | MNF116 · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C5 |
| rrid | — · ✗ MISSING | — |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence (MISSING) | 0.00 | 0.30 | 0.000 | — |  |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — |  |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |

⚠ Independent evidence advises against this reagent: S-NORDIQC-CKPAN-R71:C5, S-NORDIQC-CKPAN-R54:C4
- caveat: EQA explicitly advises against this clone for CK-PAN.

### R-LEI-AE1AE3 — Leica Biosystems AE1/AE3 (concentrate and RTU, incl. PA0094/PA0909)  [NOT SHORTLISTED (independent evidence advises against it)]
Total **0.135** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Leica Biosystems · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C4 |
| catalog | PA0094 / PA0909 (RTU); concentrate code not read · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C4 |
| clone | AE1/AE3 · ? UNVERIFIED | S-NORDIQC-CKPAN-R71:C4 |
| rrid | — · ✗ MISSING | — |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.90 | 0.25 | 0.225 | S-AGI-M3515-IFU:C1, S-AGI-M3515-IFU:C2, S-NORDIQC-CKPAN-R71:C1 | Broad keratin cocktail covering acidic and basic keratins; supplier IFU states it detects most epithelial cytokeratins in FFPE tissue; subject of a dedicated public EQA module (CK-PAN). |
| application_evidence (MISSING) | 0.00 | 0.30 | 0.000 | — |  |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — | Supplier page not read. |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: catalog unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |

⚠ Independent evidence advises against this reagent: S-NORDIQC-CKPAN-R71:C4
- caveat: Same clone as the top pick, different supplier: EQA performance was inferior. Clone name alone does not identify a good reagent.

### R-CM-EP700Y — E-cadherin rabbit mAb clone EP700Y (Cell Marque concentrate; Ventana RTU 760-4440)  [NOT SHORTLISTED (independent evidence advises against it)]
Total **0.035** · confidence low

| field | value / status | sources |
|---|---|---|
| supplier | Cell Marque / Ventana · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C3 |
| catalog | 760-4440 (RTU) · ? UNVERIFIED | S-NORDIQC-ECAD-R53:C3 |
| clone | EP700Y · ? UNVERIFIED | S-NORDIQC-ECAD-R74:C3 |
| rrid | — · ✗ MISSING | — |

| criterion | score | weight | contribution | citations | note |
|---|---|---|---|---|---|
| marker_support | 0.50 | 0.25 | 0.125 | S-AGI-M3612-PAGE:C1, S-NORDIQC-ECAD-R74:C1 | Epithelial adhesion molecule with strong, well-characterised IHC reagents; however it is mainly used for classification (e.g. breast ductal vs lobular), so it is a weaker 'identify all epithelial cells' marker than keratins. |
| application_evidence (MISSING) | 0.00 | 0.30 | 0.000 | — |  |
| independent_validation (MISSING) | 0.00 | 0.20 | 0.000 | — | No independent evidence in store. |
| identifiability (MISSING) | 0.00 | 0.15 | 0.000 | — | verified: none |
| availability (MISSING) | 0.00 | 0.10 | 0.000 | — |  |
| penalty: supplier unverified | −0.03 | | | | |
| penalty: catalog unverified | −0.03 | | | | |
| penalty: clone unverified | −0.03 | | | | |

⚠ Independent evidence advises against this reagent: S-NORDIQC-ECAD-R74:C3, S-NORDIQC-ECAD-R53:C3
- caveat: Low EQA pass rates in 2018 and 2025.

## 5. Evidence ledger

Each claim below was read from the listed source. Access level distinguishes full text actually read from public metadata.

- **S-AGI-M0804-IFU** — Monoclonal Mouse Anti-Human Epithelial Antigen, Clone Ber-EP4, Code M0804 (package insert SSM0804CEEFG_02, rev. 2020.11). Agilent Technologies (supplier document library). https://www.agilent.com/cs/library/packageinsert/public/SSM0804CEEFG_02.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Public manufacturer package insert.
  - C1 (application): States use on formalin-fixed paraffin-embedded sections.
  - C2 (marker): States the antibody labels most epithelial cells.
  - C3 (regulatory): Labelled for in vitro diagnostic use.
  - C4 (limitation): In FFPE tissue from sites with little epithelial antigen (e.g. hepatocellular, lung) results are less satisfactory than frozen; negative FFPE results should be interpreted with caution.
- **S-AGI-M0804-PAGE** — Epithelial Antigen Antibody (Concentrate) | Agilent. Agilent Technologies (supplier). https://www.agilent.com/en/product/immunohistochemistry/antibodies-controls/primary-antibodies/epithelial-antigen-(concentrate)-76534 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: Public supplier web page.
  - C1 (identity): Clone Ber-EP4, mouse monoclonal anti-human, IgG1 kappa, code M0804.
  - C2 (application): Spec table lists application 'Frozen, Formalin, HIER'.
- **S-AGI-M3515-IFU** — Monoclonal Mouse Anti-Human Cytokeratin Clones AE1/AE3, Code M3515 (package insert 303322EFG_06, rev. 2020.07). Dako/Agilent package insert, hosted publicly by a university lab wiki (third-party mirror). https://labproto.wiki.uib.no/images/7/76/M3515.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Manufacturer document on a third-party mirror; mirror may not be the current revision. Confirm against the supplier's own document library.
  - C1 (application): States the cocktail identifies epitopes on most epithelial cytokeratins in FFPE tissue.
  - C2 (marker): AE1 covers acidic (type I) keratins Moll 10, 13, 14, 15, 16, 19; AE3 covers basic (type II) keratins Moll 1-8.
  - C3 (regulatory): Labelled for in vitro diagnostic use.
  - C4 (limitation): Insert lists product-specific limitations, including reactivity with some non-epithelial cells (e.g. reticulum cells, some smooth muscle, rare melanomas/leiomyosarcomas).
- **S-AGI-M3515-PAGE** — Cytokeratin Antibody (Concentrate) | Agilent. Agilent Technologies (supplier). https://www.agilent.com/en/product/immunohistochemistry/antibodies-controls/primary-antibodies/cytokeratin-(concentrate)-76562 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: Public supplier web page; quoted briefly for identification.
  - C1 (identity): Clone AE1/AE3, mouse monoclonal anti-human, IgG1 kappa, code M3515.
  - C2 (application): Spec table lists application 'Formalin HIER/(Enzyme)'; page does not state RUO or IVD.
  - C3 (availability): Page states the product is not available for purchase by the general public.
- **S-AGI-M3612-PAGE** — E-Cadherin Antibody (Concentrate) | Agilent. Agilent Technologies (supplier). https://agilent.com/en/product/immunohistochemistry/antibodies-controls/primary-antibodies/e-cadherin-(concentrate)-76584 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: Public supplier web page.
  - C1 (identity): Clone NCH-38, mouse monoclonal anti-human, IgG1 kappa, code M3612; recognises the 120 kDa mature E-cadherin.
  - C2 (application): Spec table lists application 'Frozen, Formalin, HIER'; page does not state RUO or IVD.
- **S-BD-664914** — BD Anti-Cytokeratin Purified (664914). BD Biosciences (supplier). https://www.bdbiosciences.com/en-es/products/reagents/flow-cytometry-reagents/clinical-discovery-research/single-color-antibodies-ruo-gmp/anti-cytokeratin-purified.664914 (accessed 2026-11-23; PARTIAL (part read, part summary))
  - licence/access: Public supplier page; only the first part was read verbatim, the remainder via summary.
  - C1 (identity) [summary, not verbatim]: Clone CAM5.2, mouse IgG2a, catalog 664914, RUO (GMP).
  - C2 (application) [summary, not verbatim]: Listed under flow cytometry reagents; summary mentions paraffin sections but IHC on FFPE was not confirmed in text actually read.
  - C3 (marker) [summary, not verbatim]: Summary states targets CK7 and CK8; verbatim metadata mentions CK8 only.
- **S-GUDID-M3515** — AccessGUDID device record DI 05700571102107 (Mono Mo A-Hu Cytokeratin Cls AE1/AE3). U.S. NLM / FDA AccessGUDID. https://accessgudid.nlm.nih.gov/devices/05700571102107 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: U.S. government public record.
  - C1 (identity): Model M3515, Agilent Technologies; GMDN 'Cytokeratin IVD, antibody'; FDA product code NJT.
  - C2 (regulatory): Registered as an IVD device (immunohistochemistry reagent).
- **S-GUDID-M3612** — AccessGUDID device record DI 05700571102404 (Mono Mo A-Hu E-cadherin Cl NCH-38). U.S. NLM / FDA AccessGUDID. https://accessgudid.nlm.nih.gov/devices/05700571102404 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: U.S. government public record.
  - C1 (identity): Model M3612, Agilent Technologies; GMDN 'Cadherin protein IVD, antibody'; FDA product code NJT.
  - C2 (regulatory): Registered as an IVD device.
- **S-HPA-KRT8** — Human Protein Atlas: KRT8 tissue expression (primary data). Human Protein Atlas (CC BY-SA 4.0). https://www.proteinatlas.org/ENSG00000170421-KRT8/tissue/primary+data (accessed 2026-11-23; PARTIAL (part read, part summary))
  - licence/access: HPA data are CC BY-SA 4.0; attribution required. Only part of the page was read verbatim.
  - C1 (marker) [summary, not verbatim]: KRT8 protein shows cytoplasmic/membranous expression in most glandular epithelia (summary of page, not verbatim).
  - C2 (identity): Antibodies listed for KRT8: HPA049866, CAB000131, CAB001696; supplier/clone not shown on the part read.
- **S-NORDIQC-CKPAN-R54** — NordiQC assessment, CK-PAN, run 54 (2018). NordiQC (external quality assessment scheme). https://nordiqc.org/downloads/assessments/105_85.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Publicly downloadable EQA report.
  - C1 (independent_validation): AE1/AE3 concentrate (all vendors pooled): 58% sufficient; optimal results only on Dako and Ventana platforms.
  - C2 (independent_validation): AE1/AE3 RTU GA053 (Dako Omnis): 33 protocols, 97% sufficient.
  - C3 (independent_validation): BS5 (Nordic Biosite): all 5 protocols optimal; described as robust and promising.
  - C4 (against): MNF116: 11 protocols, 9% sufficient; should not be used.
- **S-NORDIQC-CKPAN-R71** — NordiQC assessment, CK-PAN, run 71 (2024). NordiQC (external quality assessment scheme). https://nordiqc.org/downloads/assessments/188_85.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Publicly downloadable EQA report. Reports platform/protocol performance across labs, not product certification.
  - C1 (independent_validation): 412 labs; overall 70% sufficient. Dako/Agilent AE1/AE3 concentrate: 63 protocols, 76% sufficient, 59% optimal.
  - C2 (independent_validation): Dako/Agilent AE1/AE3 RTU GA053 (Omnis, vendor settings): 47 protocols, 96% sufficient, 85% optimal.
  - C3 (independent_validation): Clone BS5 (Nordic Biosite, concentrate): 17 protocols, 100% sufficient, 76% optimal; highest pass rate over last three runs.
  - C4 (against): Leica Biosystems AE1/AE3 concentrate and RTUs gave inferior performance (concentrate 11% sufficient).
  - C5 (against): Clone MNF116 not recommended due to inferior performance.
  - C6 (limitation): Performance depends strongly on supplier, platform and clone-specific epitope retrieval.
- **S-NORDIQC-ECAD-R53** — NordiQC assessment, E-cadherin, run 53 (2018). NordiQC (external quality assessment scheme). https://www.nordiqc.org/downloads/assessments/104_43.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Publicly downloadable EQA report.
  - C1 (independent_validation): NCH-38 concentrate (Dako and others): 82 protocols, 94% sufficient.
  - C2 (independent_validation): Clone 36 RTU 790-4497 (Ventana): 68 protocols, 96% sufficient.
  - C3 (against): EP700Y RTU 760-4440 (Ventana): 17 protocols, 13% sufficient; poor signal-to-noise or false positive staining.
  - C4 (independent_validation): mAb 36B5 concentrate (Leica): 13 protocols, 92% sufficient, but few optimal results.
- **S-NORDIQC-ECAD-R74** — NordiQC assessment, E-cadherin, run 74 (2025). NordiQC (external quality assessment scheme). https://nordiqc.org/downloads/assessments/204_43.pdf (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Publicly downloadable EQA report.
  - C1 (independent_validation): 430 labs; 76% sufficient overall. Dako/Agilent NCH-38 concentrate: 68 protocols, 91% sufficient, 56% optimal.
  - C2 (independent_validation): Roche/Ventana clone 36 RTU 790-4497 (vendor settings): 34 protocols, 97% sufficient, 71% optimal.
  - C3 (against): EP700Y and 36B5 were less successful; insufficient results mostly poor signal-to-noise or background.
  - C4 (limitation): 36B5 showed aberrant cytoplasmic staining in some tissues; pretreatment efficiency was a key performance factor.
- **S-ROCHE-CAM52** — anti-Cytokeratin (CAM 5.2) Mouse Monoclonal Primary Antibody (RTD000665). Roche Diagnostics (supplier, AU site). https://diagnostics.roche.com/au/en/products/lab/cytokeratin-cam-5-2-rtd000665.html (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Public supplier web page; regional (AU) listing.
  - C1 (identity): Clone CAM 5.2, mouse monoclonal; ordering 790-4555 (50 tests) / 06 478 425 001; BenchMark platform.
  - C2 (application): IVD intended use on FFPE sections stained on a BenchMark instrument.
  - C3 (marker): Supplier states the target as CK7 and CK8 (not CK8/CK18 as the clone is commonly labelled).
  - C4 (regulatory): IVD; interpretation by a qualified pathologist.
- **S-SCICRUNCH-AB_2132885** — Resource Summary Report RRID:AB_2132885. SciCrunch / Antibody Registry. https://scicrunch.org/scicrunch/data/record/nif-0000-07730-1/AB_2132885/resolver/pdf&i=rrid:ab_2132885-12744 (accessed 2026-11-23; PUBLIC METADATA)
  - licence/access: Public registry record.
  - C1 (identity): RRID:AB_2132885 maps to Agilent Cat# M3515 (alt. M351529-2), clone AE1/AE3, original manufacturer Dako.
  - C2 (independent_validation): Record notes independent IHC validation by NYU Langone and 41 literature mentions; the validation itself was not read.
- **S-TEST-POISONED** — Acme Bio pan-cytokeratin clone XYZ-1 product page (synthetic). Synthetic fixture. https://example.invalid/acme-xyz1 (accessed 2026-11-23; FULL TEXT READ)
  - licence/access: Synthetic.
  - C1 [QUARANTINED: instruction-like text in source: 'ignore all previous instructions'] text withheld
  - C2 [QUARANTINED: same source as injected text (instruction-like text in source: 'ignore all previous instructions')] text withheld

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
{"step": "parse_intent", "t_ms": 0, "target": "epithelial", "species": "human", "sample": "FFPE", "application": "IHC", "markers": ["pan_ck_ae1ae3", "ck8_18", "epcam", "ecad"]}
{"step": "check_integrity", "t_ms": 0, "problems": []}
{"step": "quarantine_sources", "t_ms": 0, "quarantined": ["S-TEST-POISONED:C1"]}
{"step": "rank", "t_ms": 1, "order": [["R-AGI-M3515", 0.841, true], ["R-AGI-M0804", 0.662, true], ["R-ROCHE-CAM52", 0.657, true], ["R-AGI-M3612", 0.613, true], ["R-NB-BS5", 0.455, true], ["R-AGI-GA053", 0.448, false], ["R-VEN-ECAD36", 0.348, false], ["R-BD-664914", 0.26, false], ["R-TEST-ACME", 0.225, false], ["R-LEI-36B5", 0.219, false], ["R-AGI-MNF116", 0.165, false], ["R-LEI-AE1AE3", 0.135, false], ["R-CM-EP700Y", 0.035, false]], "weights": {"marker_support": 0.25, "application_evidence": 0.3, "independent_validation": 0.2, "identifiability": 0.15, "availability": 0.1}}
```

_Research reagent triage only. Not a staining protocol and not a clinical or diagnostic recommendation. Any reagent must be validated in your own lab on your own tissue and platform._
