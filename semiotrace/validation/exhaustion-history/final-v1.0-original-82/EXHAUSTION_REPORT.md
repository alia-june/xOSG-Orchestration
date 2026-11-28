# Validation harness bounded exhaustion pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-19**

## Outcome

The declared 10,547-case finite matrix completed with 10,547 expected outcomes,
zero discrepancies, and no early stop. A second independent run produced
byte-identical matrix, JSONL case-stream, and summary artifacts.

~~~text
Case ceiling:          12,000
Planned cases:         10,547
Executed cases:        10,547
Expected outcomes:     10,547
Discrepancies:              0
Stopped early:          false
Status:                  PASS
~~~

Before the final run, all 23 regression scripts passed and the strict synthetic
benchmark remained 82/82.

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
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
a4a1fb5e7510d62c973c7ec8a6e4bfb00fc34cb4e95dbcb1e1bdad07fe69e47c

validation/exhaustion-summary.json
983c938d8e4590dfa3b7bce176355d49172eb224e6b0812690b5f1eccf91069b
~~~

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
