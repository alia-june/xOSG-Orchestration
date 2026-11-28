# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at fourth discrepancy after three corrections**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The declared finite matrix remains 10,547 cases under the approved 12,000-case
ceiling. Three prior discrepancies were corrected under separate narrow
approvals and preserved before their corrections:

1. CandidateResult `"invariants": null` at case 46;
2. fixture `"expected": null` at case 105;
3. fixture `"title": []` at case 196.

After the third correction, all 23 regression scripts passed and the benchmark
remained 82/82. The unchanged matrix restarted from case 1, passed all three
corrected cases, completed 10,346 expected outcomes, and stopped at case 10,347
on a structured candidate with a null semantic level.

No structured-level correction was made. Stage 5 remains incomplete.

## Current discrepancy

~~~text
Case ID:             EX-GRAPH-LEVEL-ANALYSIS-null
Domain:              structured_levels
Expected exit code:  2 (structural error)
Actual exit code:    0 (accepted and graded pass)
Payload SHA-256:     643b1abdf438ffd94551a3763b71106b04e8fd87b548c9dc319915fb10a6ee55
~~~

The replay result contains a structured candidate equivalent to:

~~~json
{
  "value": "left_neighbor:A",
  "level": null
}
~~~

The full CandidateResult is embedded in the final row of
`validation/exhaustion-cases.jsonl` as `replay_payload`.

## Current cause

`interpretation.schema.json` requires node `level` to be one of:

~~~text
ANALYSIS
SYMBOL
SIGN
MESSAGE
IMPLICATION
~~~

The executable CandidateResult validator currently performs semantic
value-to-level consistency only when both `value` and `level` are already
strings. For a string value paired with JSON `null`, the condition is skipped.
The trace inspector also does not independently enforce the schema's level type
or enum. The malformed node therefore survives structural inspection and the
candidate is graded as a pass.

The preceding `INVALID` string-level case was correctly rejected; the defect is
the non-string bypass.

## Corrections completed before this restart

### Candidate invariants container

Present null and non-object invariant containers are rejected independently of
required-key presence. Complete Boolean objects and nonauthoritative extension
names retain their prior behavior.

### Fixture expected object

Present null and non-object expectation values are rejected independently of
required-key presence. The seven required array categories and string-entry
contract remain enforced.

### Optional fixture title

Absent titles, nonempty strings, and empty strings are accepted. Arrays,
objects, numbers, Booleans, and null titles are rejected in alignment with the
published schema.

Validation before the current restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

## Archived failure evidence

The three previous complete FAIL states are preserved at:

~~~text
validation/exhaustion-history/EX-CAND-TYPE-invariants-null/
validation/exhaustion-history/EX-FIX-TYPE-expected-null/
validation/exhaustion-history/EX-FIX-TYPE-title-array/
~~~

Each directory contains the original report, matrix, case stream, summary, and
hash manifest. The current case-10,347 failure remains in the primary exhaustion
artifacts until a further correction is separately approved.

## Declared finite matrix

~~~text
Candidate required presence:               6
Candidate field types:                    40
Candidate optional field types:            7
Fixture required presence:                 7
Fixture field types:                     133
Fixture optional field types:              7
Requirement channel placements:        5,584
Duplicate and ordering cases:            434
Invariant combinations:                4,096
Uncertainty and alternatives:             26
Structured levels:                        35
Structured required presence:             88
Structured statuses and truth:             63
Source segments and spans:                 13
Structured dependencies:                   5
CLI outcomes:                               3
                                         -----
Planned cases:                          10,547
Approved ceiling:                      12,000
~~~

## Current restart measurements

~~~text
Planned cases:          10,547
Executed cases:         10,347
Expected outcomes:      10,346
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:           200
~~~

This restart completed every declared candidate/fixture scalar-container case,
all 5,584 requirement-channel placements, all 434 duplicate/order cases, all
4,096 invariant combinations, and the earlier uncertainty cases before entering
the structured-level domain. No claim is made about the final 200 unexecuted
cases.

## Current artifacts

~~~text
runner/run_validation.py
c06239c46c39768cc0fb24f0681be6b9c8aac7f60e0356367e32303e74836bad

tests/harness_hardening_test.py
1fefa57ea02e8cfd5108ce45515ed3a447aeb44ca0242ce7ca8ce606e4010450

tests/harness_exhaustion_test.py
8776eb1ed8c66d8b7ec4055f8504f46a2b21031f669c8fb37f165df33faa6fbc

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
e1283ab0e14afa1e51f9a30861b5176f2eb166beb584c4b57dd543ec3ff0c6fb

validation/exhaustion-summary.json
deaec6c5e470ee49bfd7d062583866964bdfe49332d4a74962041602bbed93b0
~~~

The focused exhaustion regression reports:

~~~text
finite exhaustion matrix, three corrections, and graph-level stop preservation: PASS
~~~

That PASS verifies the three approved corrections and current evidence
preservation. It does not mean the remaining structured matrix or Stage 5
passed.

## Preservation

No fixture, semantic expectation, coverage annotation, interpreter rule, or
benchmark success row was modified.

~~~text
engine/minimal_interpreter.py
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b

82-fixture set
938eb1c435b15640bd452fa4dedcde80d3a4a4bdf98832cc57aef9f8d4bb1874

engine/benchmark-report.json
d732fe0c18a73b1f28b35fbd4f91e1c18564785422b2bfa0598395580168c527

engine/benchmark-report.md
8eb861ef923d3aa41bf0ff3225e6a97c0f4f8cad776a57ccafcb936e1af6c17c
~~~

## Proof boundary

This restart establishes the three focused corrections and one reproducible
structured-level schema/runtime mismatch. It does not establish the remaining
200 cells, real-world semantic accuracy, document handling, OCR, perception,
general security, or production readiness.

Resuming requires a separately approved structured-level type/enum correction,
focused regressions across the structured node collections, the full regression
and benchmark gates, and another restart from case 1.
