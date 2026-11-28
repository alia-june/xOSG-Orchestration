# SemioTrace v0.2.4

**A provenance-bounded semantic symbol interpreter.**

SemioTrace is a research prototype for constructing candidate interpretations
of symbols, signs, messages and implications while retaining the whole bearer,
source observations, evidence dependencies, provenance, alternatives and
uncertainty. It is designed for questions such as:

- How can a mark be interpreted without discarding the document or bearer that
  gives it context?
- How can competing lexical records remain visible instead of being collapsed
  into one chosen meaning?
- How can `CONFLICTED`, `NOT_APPLICABLE` and `UNRESOLVED` remain distinct?
- How can later interpretation stages trace a candidate back to exact source
  spans, rules and provider records?
- How can external evidence be carried without granting it semantic or
  execution authority?

The current implementation is deliberately narrow. It consumes structured
synthetic text bearers and caller-supplied lexical evidence. It performs no OCR,
document extraction, image or audio perception, live lexical lookup, general
natural-language understanding, truth attestation, device control or action.

## What v0.2.4 adds

v0.2.4 integrates the previously isolated `ssmi.lexical-evidence/0.1` adapter
as an optional **post-interpretation** stage. The source-only base interpreter
finishes before any lexical envelope is read. Lexical evidence therefore cannot
become an undisclosed input to the base rules or expose fixture answers.

An accepted envelope may add:

- `interpretation.lexical_evidence` records;
- source-bound rules and provenance records;
- explicit ambiguity, conflict, applicability or unresolved assessments;
- alternatives for collision and conflict cases.

It never promotes a lexical definition into `claims`. Every result enforces:

```text
authority_effect = NONE
meaning_selected = false
execution_allowed = false
score_semantics = ordering_only_not_probability
```

## Run the base interpreter

Python 3.10 or newer is sufficient for runtime operation; the interpreter and
adapter use only the standard library.

```powershell
python -B engine\minimal_interpreter.py fixtures\wb-021.json -o candidate.json
python -B runner\run_validation.py candidate.json
```

The engine reads only `fixture_id` and `bearer`. It never reads `expected`,
`forbidden_inferences`, `required_unknowns`, titles or notes as inference input.

## Run with lexical evidence

```powershell
python -B engine\minimal_interpreter.py `
  integration-fixtures\lexint-002-collision\fixture.json `
  --lexical-evidence integration-fixtures\lexint-002-collision\envelope.json `
  -o lexical-candidate.json
```

`--lexical-evidence` may be repeated. Envelopes are applied in caller-supplied
order after base interpretation. Repeating the same envelope is idempotent;
distinct valid envelopes append. If any envelope is invalid, the command exits
2 and does not create or overwrite a partial output file.

See [HOW_TO.md](HOW_TO.md) for inspection examples and
[ARCHITECTURE.md](ARCHITECTURE.md) for the evidence and authority model.

## Data and status model

The bearer is preserved in full before interpretation. Text source may be a
string or an array of supplied textual segments. Offsets are Unicode code
points, end-exclusive and local to one segment. No Unicode normalization or
source reconstruction occurs.

CandidateResult retains its established top-level fields:

```text
fixture_id
claims
unknowns
provenance
invariants
interpretation
```

The structured interpretation retains observations, occurrences, history,
rules, candidates, assessments, alternatives, provenance records,
completeness and validation information. The optional lexical extension is
additive and does not change a CandidateResult that has no lexical envelope.

Lexical states are carried as follows:

| Envelope state | Integrated state | Interpretation |
| --- | --- | --- |
| `records_available` | `AVAILABLE` | Records are present; no meaning is chosen. |
| `collision` | `COLLISION` + `AMBIGUOUS` | At least two possible records remain alternatives. |
| `conflict` | `CONFLICTED` | At least two explicitly supported conflicting alternatives remain. |
| `not_applicable` | `NOT_APPLICABLE` | Lexical analysis does not apply to the non-lexical target. |
| `unresolved` | `UNRESOLVED` | No record is available and an exact unresolved region is preserved. |

A leading record is only first in an ordering. Its score is not a probability,
confidence, truth value or authorization.

## Fixture ownership and validation boundary

The inherited benchmark corpus remains exactly 94 fixtures:

```text
SYM: 38
WB:  44
NFX: 12
```

The 82 original SYM/WB fixtures remain the green corpus. The 12 NFX fixtures
remain a locked diagnostic corpus and are expected to fail the minimal
interpreter. The eight lexical integration cases live separately under
`integration-fixtures/`; they do not alter benchmark counts or fixture answers.

Recorded successor validation includes:

- all inherited correctness, hardening, loose/fuzzy, bounded-exhaustion,
  benchmark, coverage, prototype and symbol-family tests;
- 19 adapter contract tests;
- end-to-end integration, schema, CLI atomicity and corpus-boundary tests;
- six accepted integration cases and two required adversarial rejections.

See `validation/lexical-integration-report.md` for the final packaged results.

## Repository map

```text
adapter/                 lexical evidence contract implementation
coverage/                coverage inputs and reports
engine/                  minimal interpreter, trace graph and benchmark
fixtures/                inherited 94-fixture benchmark corpus
integration-fixtures/    eight separate lexical integration cases
provenance/              source and preservation records
runner/                  validation, coverage and assurance campaigns
schemas/                 CandidateResult, interpretation and lexical schemas
tests/                   inherited and integration regressions
validation/              validation evidence and integration reports
```

## Capability boundary

SemioTrace v0.2.4 does not establish:

- real-world document or scene perception;
- OCR, layout parsing or automatic token discovery;
- authenticity or correctness of a lexical provider;
- automatic word-sense disambiguation;
- complete implementation of every lens at every semantic level;
- semantic truth, safety, legal effect or operational authority;
- permission to execute an action.

The four lenses and `OBJECT → SYMBOL → SIGN → MESSAGE → IMPLICATION` remain the
source architecture. This release exercises a bounded subset over synthetic
inputs and makes its proof limits explicit.
