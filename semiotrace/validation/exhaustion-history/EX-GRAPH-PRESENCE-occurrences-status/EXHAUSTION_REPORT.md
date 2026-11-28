# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at sixth discrepancy after five corrections**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The fixed finite matrix remains 10,547 cases under its 12,000-case ceiling.
Five separately approved corrections now pass focused tests:

1. CandidateResult invariant-container presence/type;
2. fixture expectation-object presence/type;
3. optional fixture-title type;
4. structured semantic-level type/enum;
5. all 14 interpretation-root required keys.

After the fifth correction, all 23 regression scripts passed and the benchmark
remained 82/82. The matrix restarted from case 1, completed 10,425 expected
outcomes, and stopped at case 10,426 when an occurrence record without its
required `status` field was accepted.

No nested-record required-presence correction was made. Stage 5 remains
incomplete.

## Current discrepancy

~~~text
Case ID:             EX-GRAPH-PRESENCE-occurrences-status
Domain:              structured_required_presence
Expected exit code:  2 (structural error)
Actual exit code:    0 (accepted and graded pass)
Payload SHA-256:     cc7143122c5359de5a218d60fbd4fa91da3232200820154049b13b5c4a52b3ef
~~~

The replay payload contains a valid occurrence except that its required
`status` member is absent. The full CandidateResult is embedded in the final row
of `validation/exhaustion-cases.jsonl`.

## Current cause

`interpretation.schema.json` requires every occurrence record to contain:

~~~text
id, segment, start, end, text, role, family_id, family_value, rule_id,
scope, dependency_ids, completeness, status
~~~

It also constrains occurrence status to `OBSERVED`. The trace inspector already
validates occurrence spans, text, derived identity, family linkage, rule and
dependency relationships, scope, and completeness. It does not currently check
presence of the occurrence `status` member. Because the missing field does not
participate in those other relationships, the record is accepted.

This is a nested structured-record required-field gap, distinct from the
corrected interpretation-root presence gap.

## Corrections completed before restart

The harness now enforces the first five discovered contracts while retaining
all prior semantics and extension behavior. Before the current restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

## Archived evidence

Five previous FAIL states are preserved under
`validation/exhaustion-history/`, one directory per discrepancy:

~~~text
EX-CAND-TYPE-invariants-null
EX-FIX-TYPE-expected-null
EX-FIX-TYPE-title-array
EX-GRAPH-LEVEL-ANALYSIS-null
EX-GRAPH-PRESENCE-interpretation-schema_version
~~~

Each contains its original report, matrix, case stream, summary, and manifest.

## Current measurements

~~~text
Planned cases:          10,547
Executed cases:         10,426
Expected outcomes:      10,425
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:           121
~~~

No claim is made about the 121 unexecuted cells.

## Current artifacts

~~~text
runner/run_validation.py
8e97d1dfd62c2e226aa58aada6d315872b4deb1a9b68f15dc033dddae15eccc7

tests/harness_hardening_test.py
6d8cd34698b49e4ae3dd1c952955696ff643d151655e19fa73cc07121fa258f4

tests/harness_exhaustion_test.py
3cfa02fe595b616ac017adffe7cb026251f677e15e468678f9290443fd40c157

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
87ae512c465e287ea91c8f1b9662321241403985327e78a661a5d7e8517575ff

validation/exhaustion-summary.json
8533dc13d61954d297e80e482062ab2fc6eeec4bdd3e97cc18441a50680ec5df
~~~

Focused evidence regression:

~~~text
finite exhaustion matrix, five corrections, and occurrence-status stop preservation: PASS
~~~

That PASS verifies the five approved corrections and current replay evidence.
It does not mean the nested required-presence domain or Stage 5 passed.

## Preservation and proof boundary

No fixture, semantic expectation, coverage annotation, interpreter rule, or
benchmark success row changed. `engine/minimal_interpreter.py` remains:

~~~text
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b
~~~

This restart proves five bounded corrections and one reproducible nested-record
presence gap. It does not establish the final 121 cells, arbitrary graph states,
real-world semantic accuracy, document handling, OCR, perception, general
security, or production readiness.
