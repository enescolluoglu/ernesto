# ERNESTO — Technical checkpoint v0.9.7-dev

## Scope

This checkpoint closes the planned pre-evaluation implementation sequence
when the local verification commands pass. It does not constitute a release,
a claim of production readiness or independent academic verification.

* Core: v0.8 hybrid QA, conservative repair, review and local API gateway.
* File support: CSV, XLIFF 1.2 and 2.0, TMX 1.4, paired keyed JSON, UTF-8 PO.
* Optional TBX terminology: recognized TBX 2/3 plain-term subsets.
* Unified file analysis CLI, authenticated multipart API and shared human
  review sessions. File-specific warnings and the original translation are
  retained. No automatic writeback or repair is performed.

## Local commands

```bash
python3 -m unittest -q
python3 -m pip check
python3 ernesto_v09_server.py check
python3 benchmark_regression_v08.py
```

Run the server with `ERNESTO_API_KEY` set to a fresh random key:
`python3 ernesto_v09_server.py serve`. Bind is loopback, one worker.
Upload at POST /v1/files/analyze. Fields: format, file, optional source_file
(required only for paired JSON), optional language (required for JSON and PO),
optional glossary (TBX), and optional create_review. The result can be used
with existing /v1/reviews endpoints. Narrow repair proposals remain available
through /v1/repair per segment. User-provided glossary constraints are not
currently applied by the standalone repair endpoint.

CLI example:

```bash
python3 ernesto_files.py json samples/json/tr.json --source samples/json/en.json --language tr --tbx samples/tbx/ernesto_demo.tbx
```

## Supported subset and known limitations

* UTF-8 CSV with fixed column contract; XLIFF/TMX/TBX read-only subset.
  DTD-bearing XML is deliberately rejected. Complex inline and segmented
  XLIFF structures, TMX inline codes and advanced TBX dialects remain open.
* JSON uses nested objects containing strings; lists and non-string values
  are rejected. PO requires UTF-8 and blank-separated entries with supported
  quoted-string escapes. Obsolete entries are ignored, fuzzy and plural entries
  are reported for separate review. It is not a complete GNU gettext parser.
* TBX uses exact normalized surface matching of supported plain terms, accepts
  alternative terms and pools regional variants by base language. It does
  not infer morphology, context, domain or term preference. Terms with
  unrecognized or disallowed administrative statuses are excluded.
* Different translation memory variants may be legitimate. Candidate groups
  and individual findings do not count as confirmed linguistic errors.
* API accepts at most 100 records per request, 2 MiB per file, 3 MiB combined
  file content and 4 MiB total request body under the existing gateway.
  CLI supports up to 5,000 records, 8 MiB per input.
* Local review data includes translation text; it must be protected. The
  review API is not multi-tenant. HTTPS, production identity, retention and
  load testing are outstanding. Use the secure launcher only.
* No user productivity scores or reviewer rankings are implemented.
* The existing MiniLM similarity threshold (0.65) and repair tolerance (0.05)
  are experimental. No neural batch optimization was undertaken at this stage.

## Technical sources

* [OASIS XLIFF 1.2](https://docs.oasis-open.org/xliff/v1.2/os/xliff-core.html)
* [OASIS XLIFF 2.0](https://docs.oasis-open.org/xliff/xliff-core/v2.0/os/xliff-core-v2.0-os.html)
* [TMX 1.4b](https://www.ttt.org/oscarStandards/tmx/tmx14b.html)
* [Microsoft format overview: TBX](https://learn.microsoft.com/en-gb/globalization/localization/localization-file-formats)
* [GNU gettext manual](https://www.gnu.org/software/gettext/manual/)
* [FastAPI request files](https://fastapi.tiangolo.com/tutorial/request-files/)

These are implementation references, not the academic literature review.

## Next phase: academic evaluation

Preserve the existing synthetic 50-segment development corpus and the six
negation regression examples. Prepare separate calibration and held-out data,
define annotation criteria and arrange independently reviewed examples.
Measure segment-level precision, recall, F1, per-language performance and
false alert workload. Evaluate repair accuracy and unintended changes. Compare
deterministic, polarity and neural components, document threshold calibration,
and avoid training or tuning on held-out examples. Verify academic literature,
including Konstantin Savenkov/Intento research, current language/localization
engineering studies and critical perspectives on translation technology,
translator autonomy and labor. Production hardening and orange/cat-themed
interface, GitHub publication and portfolio presentation follow the evaluation.
