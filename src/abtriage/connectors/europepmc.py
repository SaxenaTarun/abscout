"""Europe PMC REST search (public, no key). Returns open-access article metadata as leads.

Licensing: Europe PMC metadata is free to use; article full text is only usable where the
article is in the open-access subset, and its own licence (e.g. CC BY) applies. This
connector never downloads full text; it reports whether an OA full text exists.
"""
from __future__ import annotations

from abtriage.connectors.base import fetch_json, make_lead, q

API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


def search(clone_or_marker: str, cfg: dict, limit: int = 3):
    query = f'("{clone_or_marker}") AND (immunohistochemistry) AND (paraffin OR FFPE) AND OPEN_ACCESS:y'
    url = f"{API}?query={q(query)}&format=json&pageSize={limit}&resultType=lite"
    data = fetch_json(url, cfg)
    leads = []
    for r in data.get("resultList", {}).get("result", [])[:limit]:
        pmcid = r.get("pmcid")
        link = f"https://europepmc.org/article/{r.get('source','MED')}/{r.get('id')}"
        note = f"{r.get('journalTitle','')} {r.get('pubYear','')}; open-access full text available: {'yes' if pmcid else 'no'}; NOT read."
        leads.append(make_lead("europepmc", r.get("title", "(no title)"), link, note))
    return leads
