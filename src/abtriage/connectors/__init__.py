"""Optional live connectors to public sources. Off by default (offline-first).

Live results are returned as *leads* (public metadata only). They are never merged into
the scored evidence automatically: a curator must review a lead and add it to data/ first.
This keeps every scored claim traceable to a document someone actually read.
"""
from abtriage.connectors.base import Lead, fetch_json  # noqa: F401
