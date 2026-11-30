"""Human Protein Atlas gene JSON (public, CC BY-SA 4.0). Returns gene-level metadata as a lead."""
from __future__ import annotations

from abtriage.connectors.base import fetch_json, make_lead

ENSG = {"KRT8": "ENSG00000170421", "KRT18": "ENSG00000111057", "EPCAM": "ENSG00000119888", "CDH1": "ENSG00000039068"}


def gene_lead(symbol: str, cfg: dict):
    ensg = ENSG.get(symbol)
    if not ensg:
        return []
    data = fetch_json(f"https://www.proteinatlas.org/{ensg}.json", cfg)
    if data.get("Gene") != symbol:  # never trust a hard-coded ID blindly
        return [make_lead("hpa", f"HPA lookup mismatch for {symbol}", f"https://www.proteinatlas.org/{ensg}",
                          f"Returned gene {data.get('Gene')!r}, expected {symbol!r}; lead discarded.")]
    rel = data.get("Reliability (IH)") or data.get("Antibody reliability") or "not reported"
    abs_ = data.get("Antibody") or []
    note = f"HPA tissue IHC reliability: {rel}; HPA antibodies: {', '.join(abs_) if isinstance(abs_, list) else abs_}. Gene-level metadata only (CC BY-SA 4.0)."
    return [make_lead("hpa", f"HPA {symbol} ({ensg})", f"https://www.proteinatlas.org/{ensg}-{symbol}", note)]
