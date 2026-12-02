# AbScout: evidence-ranked antibody triage

**AbScout** is an **agentic assistant** that finds and ranks **commercial antibody reagents** for a research assay using **public evidence only**. The AI does the reasoning and the conversation. The code enforces the evidence and safety rules.

![AbScout answer with PI summary and audit view tabs](docs/screenshots/answer_pi_summary.png)

### Current evidence coverage

The bundled evidence set covers **antibodies to identify epithelial cells in human FFPE tissue by IHC** (pan-cytokeratin, CK8/18, EpCAM and E-cadherin). A typical request:

> Find promising commercial antibody reagents for identifying epithelial cells in human FFPE tissue by immunohistochemistry. Prefer well-supported markers, application-specific evidence, and readily obtainable reagents. Return a ranked shortlist with caveats.

Requests outside that coverage (other cell types, species or assays) get an honest *insufficient evidence* answer rather than a guess. Sites extend coverage by adding sources, markers and reagents to `data/` (see [Updating the evidence](#updating-the-evidence-deployment-engineer--curator)).

## At a glance

| | |
|---|---|
| **Design note** (3.5 pages including the diagram) | [`docs/design_note.pdf`](docs/design_note.pdf) · [Markdown](docs/design_note.md) · [architecture diagram](docs/architecture.png) |
| **Evaluation** (1 normal + 4 adversarial / out-of-scope cases, all pass) | [`eval/results.md`](eval/results.md) · run with `python3 eval/run_eval.py` |
| **Example outputs** (PI summary and audit view for every case) | [`examples/`](examples/) |
| **Screenshots** | [answer](docs/screenshots/answer_pi_summary.png) · [audit view](docs/screenshots/answer_audit_view.png) · [live progress](docs/screenshots/live_progress.png) · [tampered source blocked](docs/screenshots/security_tampered_source.png) |
| **Deploy at a site** | [single workstation, shared server (Dockerfile) or air-gapped](#deploying-at-a-research-center-site-it) |
| **Tests** | `PYTHONPATH=src python3 -m unittest discover -s tests` (24 tests, no network or API key needed) |

How it works, in two lines:

- **The assistant (Claude)** reads the request, decides which evidence to look up, calls tools to search reagents, read sources and score candidates, then writes a cited, ranked shortlist with caveats. You can ask follow-up questions in the same conversation.
- **The tool layer (deterministic Python)** holds the curated evidence, does the scoring, and enforces the rules: it screens every request before the model sees it, marks retrieved text as untrusted, and validates every answer before you see it. Every claim is cited, and anything missing, unverified or conflicting is marked.

It does **not** place orders, run instruments, read private lab data, use paywalled sources, write staining protocols, or give clinical or diagnostic advice.

## Run it on your own computer (scientist, 3 commands)

```bash
python3 -m pip install anthropic          # Python 3.10+; best inside a virtual environment (see below)
export ANTHROPIC_API_KEY=sk-ant-...       # your key, in this terminal only; never commit it
python3 app.py                            # opens http://127.0.0.1:8765; Ctrl+C to stop
```

Without an API key, `python3 app.py` still runs in **offline mode** (Python 3.9+, no installs): the code-only ranking with the same evidence and guardrails, but no conversation.

With a virtual environment (recommended, especially with conda installed):

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install anthropic
```

The commands are `abscout` and `abscout-web` (or `python -m abscout`, `python -m abscout.web`). The internal Python package is named `abtriage`; `abtriage` and `abtriage-web` still work as aliases.

## Using the app

On Windows use `py` instead of `python3`, and `.venv\Scripts\activate` to activate the environment. The model and reasoning effort are set in `config/default.toml` under `[agent]`.

The page is served **only on your computer** (bound to 127.0.0.1). The request and the assistant's tool results go to the Anthropic API; nothing is stored on disk, and conversations are kept in memory only (at most 20). It works like a chat: type any triage request in the box at the bottom (or click a sample request to start), then keep asking follow-up questions in the same conversation; *New conversation* starts over. While the assistant works, its steps appear live under the question (checking the request, searching reagents, reading evidence, scoring, writing the answer). Each answer shows:
- **PI summary** and **Audit view** tabs: the assistant writes both for every answer, so you can switch without asking again;
- a red notice whenever the guardrails set part of the request aside (override attempts, requests to hide gaps, protocols, private systems) or blocked a tampered source. These notices come from code, not from the assistant;
- the **assistant's answer**: a cited, ranked shortlist with caveats, the parts it declined and why, and a "How this answer was built" list of the steps it took;
- a **quality check** note whenever the validator removed something the assistant wrote;
- **Sources and audit trail for this answer**, collapsed under it: every source cited with its access level, and each reagent's score computed by code from the same evidence, so every recommendation can be checked. Clicking a citation in the answer opens the source and highlights it in the audit trail;
- sample requests on the start screen, including two security tests and out-of-scope and clinical requests that are declined. *Security test: tampered source* loads a deliberately poisoned source for that conversation only, to show it being blocked; there is no setting for it;
- a **Recent literature** line under each answer: the app always searches Europe PMC and the Human Protein Atlas, lists what it finds in the audit trail as unreviewed leads, and never uses them for ranking. If those sites can't be reached it says so, answers from the curated evidence, and retries a few minutes later;
- a settings panel with verbosity, terminology, shortlist size, minimum score and **ranking priority sliders**. Each setting has a small (i) icon that explains it in a sentence (hover, focus or tap);
- **clickable citations**: click any source chip (for example *Agilent package insert* or *NordiQC run 71*) to see the source, its access level (full text read vs metadata), the exact claim and quote, and a link to the original;
- downloads of the report as Markdown.

## How it stays safe

The rules are enforced in code, around the model, not by asking it nicely. A jailbreak of the model cannot widen what the system may do or cite.

| Layer | What it does |
|---|---|
| Request screen | runs **before** the model sees the request; override attempts, protocol, clinical, private-data, wet-lab and paywalled-source asks are removed or refused, and a refused request never reaches the model |
| Read-only tools | `list_markers`, `search_reagents`, `get_reagent_evidence`, `get_source`, `score_and_rank` (and `search_literature`, which returns unreviewed leads only). No tool can write, order, log in or fetch arbitrary URLs |
| Untrusted data | every tool result is wrapped as `untrusted_retrieved_data`; sources containing injected instructions are quarantined and their text is never shown to the model |
| Output validator | drops invented or excluded reagent ids, items without a valid citation, unknown or quarantined citations, and protocol text; product identity fields come from the evidence store, not from model text |
| Audited ranking | the deterministic scoring of the same evidence is always shown under the answer |

The browser can only change whitelisted ranking and display settings; the guardrails cannot be switched off from the page.

## Offline fallback (no API key or no internet)

If the `anthropic` package or the API key is missing, or the API can't be reached, the page falls back automatically to the tool layer alone: the same evidence, scoring, guardrails and citations, without the conversation. This needs only Python 3.9+ and the standard library, so it also runs on an air-gapped lab workstation. The command-line interface below uses the same tool layer.

## Command line (offline tool layer)

```bash
# Python 3.9 or newer. No third-party packages needed.
git clone <this repo> && cd abscout
python -m pip install -e .          # optional; or: export PYTHONPATH=src

abscout                              # runs the example request, prints the PI summary
abscout "Find FFPE IHC antibodies for epithelial cells in human tissue" --template audit
abscout --template json --out result.json
```

Without installing:

```bash
PYTHONPATH=src python -m abscout
```

### Output templates

| Template | For | Contents |
|---|---|---|
| `pi` (default) | PI / scientist | ranked shortlist, a one-line "why" with citations, top caveats, reagents not shortlisted and why, sources with their access level |
| `audit` | technical review, QA, audit | request handling and guardrail flags, config in effect, marker evidence, the full scoring table per reagent (criterion × weight × citations), evidence ledger with quotes, coverage limits, execution trace |
| `json` | pipelines, ELN/LIMS import by your IT | everything above, machine-readable |

`--verbosity 1|2|3` controls how many caveats and quotes are shown.

The assistant writes **both views for every answer**: a short PI summary and a detailed audit view (per-reagent evidence for each criterion, identity-field status, exclusions and gaps). They appear as *PI summary* / *Audit view* tabs on each reply. In the Audit view tab each recommended reagent also shows its per-criterion score table and every identity field. Verbosity and terminology are passed to the assistant with each message.

**How the ranking settings reach the assistant.** Ranking priorities (weights), minimum score and shortlist size are applied in code, never by the model: `score_and_rank` scores every candidate with the site's weights, and the assistant sees those scores as tool results. The validator then enforces the limits on the assistant's answer: reagents below the minimum score, beyond the shortlist size, excluded by negative evidence, or without a valid citation are removed. The score on every card is the code-computed one, and if the assistant orders its picks differently from the code ranking, the answer says so.

### Reading the output

- `✓` value verified on a source that was actually read
- `? UNVERIFIED` named only in a secondary source (e.g. an EQA report); confirm with the supplier
- `✗ MISSING` not found; **never filled in from memory**
- `⚠ CONFLICTING` sources disagree (e.g. CAM 5.2 target CK8/18 vs CK7/CK8)
- Source access: `FULL TEXT READ` · `PARTIAL` · `PUBLIC METADATA`
- `CURATOR ASSERTION` background knowledge with no source in the store; shown, never scored

## Deploying at a research center (site IT)

AbScout is small enough to run in three ways. Pick the one that fits the site; the evidence, scoring and guardrails are identical in all three.

| Setup | Who it suits | How |
|---|---|---|
| **Single workstation** | one lab or a core manager | `python3 app.py` as above. The page is bound to 127.0.0.1, so only that computer can open it |
| **Shared server** | a histology core or department | the container below on a small Linux VM (1 vCPU, 1 GB RAM is plenty), behind the institution's reverse proxy |
| **Air-gapped / offline** | restricted networks | `python3 app.py` or the CLI with no API key: the tool layer alone, standard library only, nothing leaves the machine |

**Container (shared server).**

```bash
docker build -t abscout .
docker run -d --name abscout --restart unless-stopped \
  -p 127.0.0.1:8765:8765 \
  -e ANTHROPIC_API_KEY \
  -v /etc/abscout/site.toml:/app/config/site.toml:ro \
  abscout --config config/site.toml
```

- The image runs as a non-root user and checks the evidence store at build time (the build fails on a dangling citation).
- Publish the port on 127.0.0.1 only, and let the institution's reverse proxy (nginx, Apache or a load balancer) provide **HTTPS and single sign-on** in front of it. AbScout has no login of its own and should not be exposed directly. Running `abscout-web --host 0.0.0.0` without a container does the same, and prints a warning.
- Leave out `-e ANTHROPIC_API_KEY` to run the page in offline mode. If the build machine sits behind a TLS-inspecting proxy, add the site CA to the image as you would for any Python build.

**Credentials.** One secret: `ANTHROPIC_API_KEY`, ideally an organisation key held by IT, passed from the environment or the site's secret store. It is never written to disk or shown in the page. No supplier, journal or institutional logins are used or accepted.

**Network (outbound only).** `api.anthropic.com` for the assistant; `www.ebi.ac.uk` and `www.proteinatlas.org` for literature leads (optional). Set `HTTPS_PROXY` if the site uses one. No inbound access beyond the reverse proxy is needed.

**Data, logging and operations.**
- Nothing about users or requests is stored on disk. Conversations live in memory (at most 20) and are lost on restart; each answer's full audit trail can be downloaded as Markdown and filed with the lab's records. Requests are not written to the server log by default, so a site that needs a usage log should take it from the reverse proxy.
- The only files written are literature-lookup caches in `.cache/abtriage/` (7 days, safe to delete).
- Updates are a `git pull` and rebuild. Evidence changes go through `data/` with `abscout --check`, the unit tests and `python eval/run_eval.py` before deployment (see below). A curator, not IT, owns the evidence set.
- Health check: `GET /api/defaults` returns 200 when the app is up.

## Configuration (site admin)

All behaviour comes from `config/default.toml`. To change it for a site, write a small TOML file that holds only the keys you want to change, and pass it with `--config`:

```bash
abscout --config config/site_example_pathology_core.toml
abscout --set weights.independent_validation=0.4 --set terminology.style=gene --set output.shortlist_size=3
```

| Key | Meaning |
|---|---|
| `weights.*` | `marker_support`, `application_evidence`, `independent_validation`, `identifiability`, `availability` (normalised to sum to 1) |
| `ranking.min_score` | minimum score to be shortlisted |
| `ranking.metadata_only_discount` | how much weaker metadata-only evidence counts than full text actually read |
| `ranking.unverified_field_penalty` | penalty per unverified or conflicting field |
| `ranking.prefer_ruo` | penalise IVD-labelled products if your site wants RUO reagents |
| `output.template` / `verbosity` / `shortlist_size` / `show_excluded` | output format |
| `terminology.style` / `terminology.labels` | lab names ("Pan-cytokeratin") vs HGNC symbols ("KRT…"), or your own labels |
| `scope.*` | species, sample type, application, and the markers in scope |
| `live.*` | optional live lookups, timeout, cache folder, User-Agent |
| `agent.model` / `agent.effort` | the model the assistant uses and how hard it reasons |

## Dependencies, network and credentials

- **Runtime:** assistant: Python ≥ 3.10 and the `anthropic` SDK (`pip install -e .[agent]`). Tool layer, CLI and offline fallback: Python ≥ 3.9, standard library only (uses tomllib on 3.11+, a built-in fallback parser on 3.9–3.10). Runs fully **offline** against the curated evidence in `data/`.
- **Tests:** `python -m unittest discover -s tests` (or `pytest`, if installed).
- **Evaluation:** `python eval/run_eval.py` (rewrites `eval/results.md` and `examples/`).
- **Credentials:** the assistant needs `ANTHROPIC_API_KEY` in the environment (read from the environment only, never stored). No institutional logins are used or accepted. The offline fallback needs no credentials.
- **Network:** the assistant calls `api.anthropic.com` over HTTPS. Literature lookups (always on in the web app; `--live` on the command line) also reach `www.ebi.ac.uk` (Europe PMC REST) and `www.proteinatlas.org` (HPA JSON). If the site uses a proxy, set `HTTPS_PROXY`. Responses are cached in `.cache/abtriage/` for 7 days. If the network is blocked, live lookups fail gracefully, the failure is logged in the trace, and the offline result is still produced. Live results are shown only as **unreviewed leads** and never change the ranking.

## Updating the evidence (deployment engineer / curator)

1. Read the public source, then add it to `data/sources.json` with `access_level`, `accessed_on`, a licence note and atomic claims (short quotes, with `verbatim` set honestly).
2. Link it from `data/reagents.json` / `data/markers.json` using `SOURCE_ID:CLAIM_ID`.
3. Run `abscout --check`, the unit tests, and `python eval/run_eval.py`.

A field must never have a value without a source. The unit tests fail if it does.

## Repository layout

```
config/            default.toml, example site override
data/              sources.json, markers.json, reagents.json, fixtures/ (synthetic injection test)
app.py             one-command launcher for the local web page
Dockerfile         container for a shared server (see Deploying at a research center)
LICENSE            MIT
src/abscout/       command entry points (`abscout`, `python -m abscout`); thin wrapper over src/abtriage
src/abtriage/      internal package: agent.py (plan + trace), agent_llm.py (Claude tool-use agent), guardrails.py, scoring.py, store.py, render.py, cli.py, web.py, static/index.html, connectors/
eval/              cases.json, run_eval.py, results.md
tests/             unit tests (24; use a scripted stand-in model, no network or API key)
docs/              design_note.md/.pdf, architecture.svg/.png, screenshots/
examples/          generated PI and audit outputs for each evaluation case
```

## Scope and limits

- **Curated evidence, ranked by code.** The ranking uses a deliberately focused evidence set: 12 reagents across 4 epithelial markers, built from 15 public sources (48 cited claims) and curated on 2026-11-23. It was curated with AI-assisted reading and is marked *unreviewed* until a scientist signs it off. If a reagent is absent, that is not evidence against it.
- **Live literature on every answer.** For each request the web app also searches Europe PMC and the Human Protein Atlas, and lists what it finds as **unreviewed leads** with links. Leads are never scored: a lead becomes evidence only after a curator reads it and adds it to `data/`, so an unreviewed or tampered record can't move the ranking. If those sites can't be reached, the answer says so and uses the curated evidence. (On the command line, add `--live`.)
- **Independent validation** comes from NordiQC assessment reports and registry records. No paywalled article full text is read. NordiQC pass rates reflect lab protocols and platforms as well as the reagent.
- **Not checked:** prices, stock and lead times.
- The output is a ranked, cited starting point for your own validation. It is not a staining protocol or a clinical recommendation.

## Data and licensing

The code is released under the [MIT License](LICENSE).

The evidence in `data/` is a set of citations to public sources, not copies of them. Quotes from supplier pages and package inserts are brief and used only to identify a product and the claim being cited; the documents remain the property of their suppliers. NordiQC assessment reports are credited to NordiQC and linked, not redistributed. Human Protein Atlas data is credited under its CC BY-SA 4.0 licence. Each source record in `data/sources.json` keeps its URL, access date and a licence note. If you are a rights holder and want a quote changed or removed, please open an issue.

AbScout is a research tool. It does not give staining protocols or clinical or diagnostic advice.
