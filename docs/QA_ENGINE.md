# ERNESTO — Quality Assurance Engine

> Historical v0.5 design record. For the current release candidate, see [Architecture](../ARCHITECTURE.md) and [Project status](../PROJECT_STATUS.md). Statements below describe the earlier implementation.


Version: 0.5
Status: Research Prototype

## 1. Purpose

The QA engine identifies translation segments
that may require human linguistic review.

It combines structural heuristics with
domain-sensitive semantic rules.

Detected signals are review candidates,
not automatically confirmed translation errors.

## 2. Supported Languages

Source language: English

Target languages:

- German (de)
- French (fr)
- Spanish (es)
- Italian (it)
- Turkish (tr)

## 3. Structural QA Engine

Module: ernesto_v02.py

### 3.1 Protected Content

The engine excludes selected protected
content during lexical analysis:

- URLs
- Curly-brace placeholders
- Markup tags
- Email addresses
- Known product names
- User-supplied allowed words

Exclusion from lexical analysis does not
establish structural integrity.

### 3.2 Exact Copy Detection

When non-empty lexical tokens remain,
identical source and target strings
produce an Exact copy signal.

Protected-only segments can remain unflagged.

### 3.3 English Lexical Density

The engine uses a predefined English
vocabulary and command verb list.

A Likely English signal requires:

- At least three distinct English markers.
- English marker density of at least 60%.

These thresholds are heuristic and have
not been independently calibrated.

### 3.4 Opening Command Detection

An English command signal is generated
when the target retains the source's
opening English command verb and contains
at least two analyzed tokens.

### 3.5 Structural Signal Priority

The classify function returns one
priority-ordered structural signal:

1. Exact copy
2. Likely English
3. English command
4. No added signal

## 4. Semantic QA Engine

Module: ernesto_v03.py

The semantic engine extends structural
audit records using regular-expression rules.

Source and target strings are case-folded,
and protected content is removed before
semantic pattern matching.

### 4.1 Terminology Ambiguity

Risk: Medium

The engine identifies possible legal
translations of the English word trial
in software or unknown domains.

Example:

Source: Start your free trial.
Target: Inizia il tuo processo gratuito.

The rule is suppressed when selected
legal context markers occur in the source.

### 4.2 Semantic Mismatch

Risk: High

The engine detects selected cases where
renew is translated as restart.

Example:

Source: Your subscription will renew.
Target: Ihr Abonnement wird neu gestartet.

The rule identifies a possible change
in the intended operation.

### 4.3 Temporal Semantics

Risk: High

The engine detects possible changes from
a delayed event to a time window.

Example:

Source: Your subscription will expire in 5 days.
Target: Aboneliginiz 5 gun icinde sona erecek.

The rule uses numeric English time
expressions and target-language patterns.

It does not independently establish
whether the target is semantically incorrect.

### 4.4 Mixed Language

Risk: Medium

The engine detects an unchanged upgrade
token in supported target languages.

Approved terminology and legitimate
English borrowings require human review.

## 5. Context Handling

Supported command-line domain values:

- unknown
- software
- legal
- medical

A record-specific domain can override
the command-line domain.

Domain sensitivity is currently limited.
The engine does not use document-level
context or neural contextual representations.

## 6. Review Status

Prior:
The input record already contains QA flags.

Added:
A new structural or semantic signal
flags a previously unflagged record.

Unflagged:
No existing flag or implemented detection
rule has flagged the record.

Unflagged does not mean error-free.

## 7. Semantic Risk Aggregation

Multiple semantic rules can match
the same translation record.

The aggregated semantic risk is:

- High if any semantic hit is high risk.
- Medium if semantic hits exist but
  none are high risk.
- Empty if no semantic rule matches.

These risk levels are internal heuristics,
not validated MQM severity classifications.

## 8. Output Fields

Structural audit fields:

- id
- target
- source
- revised
- original_flags
- signal
- evidence
- status

Additional semantic audit fields:

- domain
- semantic_categories
- semantic_evidence
- risk
- v03_status

## 9. Known Limitations

- Limited English vocabulary coverage.
- Language-specific pattern limitations.
- Potential false positives from borrowings.
- Limited domain-sensitive disambiguation.
- No general omission detection.
- No general addition detection.
- No general negation verification.
- No document-level context modeling.
- No neural semantic similarity.
- No calibrated confidence estimates.

## 10. Planned Research Extensions

Future research will investigate:

- MQM-aligned error classification.
- Multilingual contextual embeddings.
- Reference-free quality estimation.
- Neural semantic evaluation.
- Domain-aware terminology validation.
- Confidence calibration.
- Hybrid rule-based and neural detection.
- Independent multilingual evaluation.

These methods are planned extensions,
not implemented capabilities.

## 11. Academic Research Policy

Future QA rules and models must be
supported by documented research where
applicable.

Academic references must be verified.

Each research-driven extension must
record its hypothesis, implementation,
evaluation results and limitations.

Priority research sources include
verified academic publications by
Konstantin Savenkov and current research
in language and localization engineering.

The existing heuristic rules must not
be retrospectively attributed to papers
that were not used in their development.
