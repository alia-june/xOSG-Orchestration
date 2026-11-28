# Validation harness bounded exhaustion pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-19**

## Outcome

The declared 10,547-case finite matrix completed with 10,547 expected outcomes,
zero discrepancies, and no early stop. Two isolated v1.1 runs produced
byte-identical matrix, JSONL case-stream, and summary artifacts before the
verified artifacts were promoted to `validation/`.

~~~text
Case ceiling:          12,000
Planned cases:         10,547
Executed cases:        10,547
Expected outcomes:     10,547
Discrepancies:              0
Stopped early:          false
Status:                  PASS
~~~

## Fixture ownership boundary

Matrix document version 1.1 makes the completed campaign's fixture ownership
explicit:

~~~text
Fixture scope:              immutable_original_corpus
Fixture count:              82
Excluded fixture prefixes:  NFX-
~~~

The 12 new semantic fixtures remain owned by the separately locked expanded
benchmark. A declaration-only sizing check establishes that including them
would produce 11,312 cumulative cases: 765 more than this completed campaign.
That expanded exhaustion campaign was neither executed nor published.

## Corrected contracts

Seven separately approved corrections were made, with every pre-correction FAIL
state preserved under `validation/exhaustion-history/`:

1. CandidateResult invariant-container presence/type;
2. fixture expectation-object presence/type;
3. optional fixture-title type;
4. structured semantic-level type/enum;
5. 14 interpretation-root required fields;
6. 74 nested structured-record required fields;
7. structured `status` and `truth_assessment` string types.

Empty strings remain type-valid where no existing special semantic constraint
applies. Existing `CONFLICTED`, `NOT_APPLICABLE`, and explicit ambiguity rules
remain enforced.

## Determinism

The first PASS comparison exposed a random temporary path in the final CLI
diagnostic row. The campaign now normalizes only that replay-source locator to
its stable case ID. Validator behavior and outcomes are unchanged. Regenerated
production artifacts matched the independent run byte-for-byte.

## Final artifacts

~~~text
validation/exhaustion-matrix.json
fbfa6898cf10ad51d9cc9c768cf771f8105d1081b363d0d476e9e080badc7c93

validation/exhaustion-cases.jsonl
a4a1fb5e7510d62c973c7ec8a6e4bfb00fc34cb4e95dbcb1e1bdad07fe69e47c

validation/exhaustion-summary.json
fadf29ea3aa3f267242fc5c1f2d5befa31492203cf7d630fc710a7b2ddeb46e4
~~~

The prior finalized v1.0 artifacts and report are preserved unchanged, with a
SHA-256 manifest, under
`validation/exhaustion-history/final-v1.0-original-82/`.

## Preservation and proof boundary

No fixture, semantic expectation, coverage annotation, or interpreter rule was
changed. `engine/minimal_interpreter.py` remains:

~~~text
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b
~~~

PASS establishes only the declared finite matrix. It does not establish OCR,
document support, visual perception, unrestricted natural-language
interpretation, real-world semantic accuracy, general security, or production
readiness. New semantic fixtures remain separately gated.
