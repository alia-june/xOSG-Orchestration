# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at third discrepancy after two corrections**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The finite matrix remains 10,547 planned cases under the approved 12,000-case
ceiling. Two prior discrepancies were corrected under separate narrow
approvals, with their original evidence archived before each correction:

1. case 46 rejected CandidateResult `"invariants": null` after correction;
2. case 105 rejected fixture `"expected": null` after correction.

After the second correction, all 23 regression scripts passed and the synthetic
benchmark remained 82/82. The unchanged matrix restarted from case 1, passed
both corrected cases, and stopped at case 196:

~~~json
"title": []
~~~

The fixture schema declares `title` as a string when present. The expected
outcome was structural-error exit code 2. The fixture validator returned
structural-success exit code 0.

No title-field correction was made. Stage 5 remains incomplete.

## Current first discrepancy

~~~text
Case ID:             EX-FIX-TYPE-title-array
Domain:              fixture_optional_field_types
Expected exit code:  2 (structural error)
Actual exit code:    0 (structurally accepted)
Payload SHA-256:     3ccc0056a88fc6d20f1551ebc983702b7e3e1149eb786e1f2889db93f5ae9012
~~~

The exact fixture is embedded in the last row of
`validation/exhaustion-cases.jsonl` as `replay_payload`.

## Current cause

`validate_fixture_structure` does not currently validate the optional `title`
field. A string, empty string, array, object, number, Boolean, or null value is
therefore ignored by the executable structural validator. The published
`validation-case.schema.json` defines `title` with JSON type `string`.

The discovered array acceptance is an optional-field schema/runtime mismatch.
It is distinct from the two corrected absent-versus-present-null branches.

## Corrections completed before this restart

### Candidate invariants container

The validator now distinguishes a missing `invariants` key from a present null
or otherwise non-object value. Focused tests cover missing, null, array, string,
number, Boolean, empty object, valid six-Boolean object, non-Boolean member, and
extension-name behavior.

### Fixture expected object

The validator now distinguishes a missing `expected` key from a present null or
otherwise non-object value. Focused tests cover missing, null, array, string,
number, Boolean, empty object, complete seven-array object, non-array category,
non-string category member, and unknown category behavior.

Validation before the current restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

## Archived failure evidence

The previous complete FAIL states are preserved at:

~~~text
validation/exhaustion-history/EX-CAND-TYPE-invariants-null/
validation/exhaustion-history/EX-FIX-TYPE-expected-null/
~~~

Each directory contains its original report, matrix, case stream, summary, and
a hash manifest. These snapshots are historical evidence and are not current
campaign outputs.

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

The matrix is exhaustive only over these declared finite domains. Arbitrary
strings, unbounded sizes, arbitrary nesting, arbitrary graph sizes, and other
mathematical combinations are explicitly outside the claim.

## Current restart measurements

~~~text
Planned cases:          10,547
Executed cases:            196
Expected outcomes:         195
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:        10,351
~~~

The first 195 cases behaved as expected. No claim is made about the 10,351
unexecuted matrix cells.

## Current artifacts

~~~text
runner/run_validation.py
e650ed6124b4ff153d5ddec1bf3ac041ba73069517368ac55439f0bcb6c80071

tests/harness_hardening_test.py
784edef472942e69f02cba89fc9aae4ce547bc92b0d4ba6542e9300fc4830424

tests/harness_exhaustion_test.py
e62a7ac9a7058d670e0adc978d7abfb0cacf68a5cc6fa2e47b42810e4368afbb

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
a73bbf51a761a7d9d26e5092308d373ac91d5b4bb79d56d675d9b7c240edd175

validation/exhaustion-summary.json
746c4d7af5bff803a8da4242c69743e2453853504bde44361d0838eecd69eb81
~~~

The focused exhaustion regression reports:

~~~text
finite exhaustion matrix, two null corrections, and title-type stop preservation: PASS
~~~

That PASS establishes the fixed matrix declaration, both prior corrections,
and preservation of the current stop. It does not mean Stage 5 passed.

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

This restart proves the two approved corrections for their focused cases and
one reproducible optional-title mismatch. It does not establish the unexecuted
matrix cells, real-world semantic accuracy, document handling, OCR, perception,
general security, or production readiness.

Resuming requires a separately approved title-type correction, focused optional
field tests, a complete regression and benchmark run, and another restart of
the unchanged matrix from case 1.
