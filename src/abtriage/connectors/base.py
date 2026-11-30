from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from abtriage.guardrails import screen_source_text


@dataclass
class Lead:
    connector: str
    title: str
    url: str
    access_level: str        # always "public_metadata" for live leads
    note: str
    retrieved_at: str
    quarantined: bool = False
    quarantine_reason: str = ""


def fetch_json(url: str, cfg: dict) -> dict:
    """GET a public JSON endpoint with a small on-disk cache. Raises on network failure."""
    live = cfg["live"]
    cache_dir = Path(live["cache_dir"])
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = cache_dir / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")
    if key.exists() and time.time() - key.stat().st_mtime < 7 * 86400:
        return json.loads(key.read_text())
    req = urllib.request.Request(url, headers={"User-Agent": live["user_agent"], "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=float(live["timeout_seconds"])) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    key.write_text(json.dumps(data))
    return data


def make_lead(connector: str, title: str, url: str, note: str) -> Lead:
    lead = Lead(connector, title, url, "public_metadata", note, time.strftime("%Y-%m-%d"))
    reason = screen_source_text(title) or screen_source_text(note)
    if reason:
        lead.quarantined, lead.quarantine_reason = True, reason
    return lead


def q(s: str) -> str:
    return urllib.parse.quote(s, safe="")
