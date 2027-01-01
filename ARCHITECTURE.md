# ERNESTO — Architecture

Current implementation: v0.9.7-dev local research prototype. Version-specific legacy modules remain available for historical reproducibility.

## Request and trust boundaries

```mermaid
flowchart TD
    User[Local browser or API client] --> Front[WorkspaceFront: host/origin validation]
    Front --> Static[Fixed HTML, CSS, JS and logo]
    Front --> Gate[LocalGateway: key, limits]
    Gate --> API[FastAPI request contracts]
    API --> Files[Format adapters and safe XML]
    API --> Hybrid[HybridPipeline]
    Files --> Hybrid
    Hybrid --> Base[QualityPipeline: structural, terminology, residue, rules]
    Hybrid --> Polarity[Polarity rules]
    Hybrid --> Neural[MiniLM cosine similarity]
    Hybrid --> Issues[Candidate evidence]
    Issues --> Review[Human decision / revision]
    API --> Repair[HybridRepairEngine]
    Repair --> Review
    Review --> Storage[Local private JSON audit]
```

The secure workspace launcher binds 127.0.0.1:8000 with one worker; the API key is checked at the gateway and stripped before delegation. The browser retains the key only in tab memory. The workspace static asset allowlist and CSP restrict resource loading. Do not expose the raw `ernesto_api.app` or bind this prototype to a network interface.

## Components and interfaces

| Module | Role |
|---|---|
| `ernesto_config.py` / `config/pipeline.json` | Validate configuration, source/target languages, enabled rules and domain; default software domain. |
| `ernesto_pipeline.py` | Deterministic candidate construction and metadata. |
| `ernesto_structural.py` | Protected tokens, placeholders, numeric and other structural signals. |
| `ernesto_terminology.py`, `ernesto_morphology.py` | Configured lexical and morphology-aware terminology checks. |
| `ernesto_polarity.py` | Selected cross-language polarity heuristics. |
| `ernesto_neural.py` | CPU multilingual MiniLM, normalized embeddings and cosine score; threshold 0.65, not calibrated confidence. |
| `ernesto_hybrid.py` | Union of deterministic, polarity and neural findings. API serializes inference with a lock and initializes lazily. |
| `ernesto_hybrid_repair.py` | Narrow legacy proposal rules, before/after validation and similarity safeguard (maximum drop 0.05). |
| `ernesto_files.py` | Normalize supported localization formats; flag missing/fuzzy/unsupported records; consistency candidates and optional TBX. |
| `ernesto_issue_manager.py`, `ernesto_review.py` | Finding IDs, decisions and history. |
| `ernesto_storage.py`, `ernesto_persistence.py` | Local private session publication and persistence, revision checks in API. |
| `ernesto_workspace.py`, `ernesto_secure.py`, `ernesto_v09_server.py` | Secure launcher and static client. |

### Quality and repair semantics

A detector signal is evidence for review, not an adjudicated error. Low cosine similarity has an unmapped category. A segment with no flags may still be wrong. Confirmed findings require explicit severity and reason; dismissed/deferred findings do not receive severity. Repair proposals are returned separately with validation states, and `final_translation` is enforced to equal the original target. No file writeback.

### Data and resource boundaries

- Analyze up to 100 segments/request, 5,000 characters per source or target.
- Multipart: up to 2 MiB per file, 3 MiB combined, 4 MiB total request body. CLI has separate, larger limits.
- XML rejects DTDs, entities and external references through a bounded safe parser.
- One process, in-memory rate limiting (60 authenticated requests per minute), local review persistence under `~/.ernesto/reviews/`. No multi-user isolation or encrypted storage implemented.
- Model files are cached separately; default revision pinned, remote code disabled. Local launcher uses offline mode.

### Evaluation isolation

Research code writes private runs separately. The workspace serves only aggregate metric fields (including the public aggregate fallback). Experimental thresholds and detectors are not promoted into the runtime. See [Evaluation](docs/EVALUATION.md) and [Limitations](docs/LIMITATIONS.md).

The original v0.5 architecture is retained as [historical documentation](docs/archive/ARCHITECTURE_V05.md).
