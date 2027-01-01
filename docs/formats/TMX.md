# TMX 1.4 support (0.9.4-dev)

Technical reference: [TMX 1.4b specification](https://www.ttt.org/oscarStandards/tmx/tmx14b.html).
This module reads unnamespaced, plain-text TMX 1.4 files with English source
and configured target languages. It respects per-unit source-language
overrides. Input is never overwritten. DTD-bearing documents and inline
markup are outside the accepted subset; the former are rejected and the
latter are reported as unsupported. Reports contain translation text and
should remain private. Maximum input size is 8 MiB.

Consistency candidates group NFC-normalized identical sources by full source
and target locale. Exact duplicate translations are counted separately.
Different translations may be legitimate depending on context; no error or
preferred translation is assigned automatically. No worker identity,
performance ranking or translation memory metadata is included in reports.

Run from the project root:
`python3 ernesto_tmx.py samples/tmx/ernesto_demo.tmx`

Future work: inline code preservation, DTD-safe import of common CAT
exports, larger files, context-specific consistency and review integration.
