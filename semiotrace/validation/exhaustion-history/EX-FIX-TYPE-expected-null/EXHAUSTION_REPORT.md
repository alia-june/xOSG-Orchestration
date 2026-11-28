# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at next discrepancy after one correction**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The finite matrix remains 10,547 planned cases under the approved 12,000-case
ceiling. The original run stopped at case 46 because a CandidateResult with
`"invariants": null` was accepted. That evidence was archived byte-for-byte,
the narrowly approved candidate-invariants correction was applied, all 23
regression scripts passed, and the production benchmark remained 82/82.

The unchanged matrix was then restarted from case 1. It passed the corrected
case 46 and stopped at case 105, the next independent discrepancy:

~~~json
"expected": null
~~~

The fixture schema requires `expected` to be an object containing seven
required arrays. The expected result was structural-error exit code 2. The
fixture validator instead returned structural-success exit code 0.

No fixture-side correction was made. Stage 5 remains incomplete.

## Current first discrepancy

~~~text
Case ID:             EX-FIX-TYPE-expected-null
Domain:              fixture_field_types
Expected exit code:  2 (structural error)
Actual exit code:    0 (structurally accepted)
Payload SHA-256:     307aee3519f9bf14fbf49fd321ce6d34dfee5a59fd807960ad4e5b8fdb6a374c
~~~

The exact replay fixture is embedded in the last row of
`validation/exhaustion-cases.jsonl`.

## Current cause

`validate_fixture_structure` obtains the fixture field with
`f.get("expected")` and applies object validation only when that returned value
is not `None`. A required key that is present with JSON `null` therefore passes
the initial required-key check and bypasses the later type check.

This is the fixture-side version of an absent-versus-present-null distinction,
but it occurs in a separate validator branch from the corrected CandidateResult
invariants branch. It was not included in the approved narrow correction.

## Correction completed before restart

The approved correction changed only candidate invariant-container validation.
The validator now checks key presence separately from the value and rejects a
present non-object value, including JSON `null`.

Focused coverage now verifies:

- missing `invariants` is rejected;
- `invariants: null` is rejected;
- array, string, number, and Boolean containers are rejected;
- an empty object is rejected for missing required invariant fields;
- a complete six-Boolean invariant object passes;
- a non-Boolean required invariant member is rejected;
- nonauthoritative extension invariant names remain allowed.

Validation before restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

## Original failure preservation

The original case-46 report, matrix, case stream, and summary were copied before
the correction to:

~~~text
validation/exhaustion-history/EX-CAND-TYPE-invariants-null/
~~~

The directory contains a manifest with the original hashes. The preserved
files remain evidence of the pre-correction result and are not current campaign
outputs.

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

The channel domain places every declared required or forbidden fixture value in
all eight subsets of claims, unknowns, and provenance. The invariant domain is
the complete Cartesian product of `true`, `false`, `missing`, and
`non_boolean` across all six required invariant fields.

The matrix prunes arbitrary strings, unbounded sizes, arbitrary nesting,
arbitrary graph sizes, and mathematical combinations outside the declared
domains. It is exhaustive only over the recorded finite matrix.

## Restart measurements

~~~text
Planned cases:          10,547
Executed cases:            105
Expected outcomes:         104
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:        10,442
~~~

The first 104 restarted cases behaved as expected. Case 105 was preserved and
execution did not proceed into later domains. No claim is made about the 10,442
unexecuted cells.

## Current artifacts

~~~text
runner/run_validation.py
d29253c288b9ac9003208df9dd94bcebe3bc60b5ffa4293f2c0da4d357eb1b89

runner/exhaustion_campaign.py
22607bf0a92bff1bd253246d01a9c3f9fe0df0e125ad880859f69895fa3092cf

tests/harness_hardening_test.py
d1e04c12328ea1a07873fc2f936152f675ca11fdc419f8e732f95a54dce5fee7

tests/harness_exhaustion_test.py
7c774336678f179d28a1c44b88581ce60483bf2ff78f0072e8ee33f5e86d745b

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
b21fdbb1047d280c5271e8e417c065317ea2a1e1ec2f66f7f96a849e7df4a527

validation/exhaustion-summary.json
3a8d72cb3e2dea5547bf2e8873bf88b131e6dd3781f3ceda5638fda79baaaaa0

validation/exhaustion-history/EX-CAND-TYPE-invariants-null/MANIFEST.md
aa9a1e2fdf83157dd1371dbaef0276478eb0850f37baf42724f3d8a8a499d4e5
~~~

The focused exhaustion regression reports:

~~~text
finite exhaustion matrix, invariant-null correction and next-stop preservation: PASS
~~~

That PASS means the matrix remains stable, the first correction is enforced,
and the current stop is preserved. It does not mean the exhaustion stage passed.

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

The restart proves that the approved CandidateResult invariant-null defect is
corrected for the focused cases and that one new fixture-schema discrepancy is
reproducible. It does not establish the behavior of the remaining matrix cells,
real-world semantic accuracy, document handling, OCR, perception, general
security, or production readiness.

Resuming requires a separately approved fixture-`expected` correction, focused
absent-versus-null coverage, a complete regression and benchmark run, and a
restart of this same matrix from case 1.
