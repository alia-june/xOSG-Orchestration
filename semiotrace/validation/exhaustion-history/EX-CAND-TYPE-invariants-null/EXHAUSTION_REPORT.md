# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at first discrepancy**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The finite exhaustion matrix was declared before execution with 10,547 planned
cases under the approved 12,000-case ceiling. Execution stopped at case 46, the
first expectation discrepancy, as required by the production scope.

The validator accepted a CandidateResult containing:

~~~json
"invariants": null
~~~

The published CandidateResult schema requires `invariants` to be an object
containing all six required Boolean invariant fields. The expected outcome was
therefore structural-error exit code 2. The executable validator instead
returned structural-success exit code 0.

No validator correction was made in this tranche. Stage 5 remains incomplete.

## First discrepancy

~~~text
Case ID:             EX-CAND-TYPE-invariants-null
Domain:              candidate_field_types
Expected exit code:  2 (structural error)
Actual exit code:    0 (structurally accepted)
Payload SHA-256:     44f143c4a403510212ae3ca5fa1c564ce5fdb48a4696f0f23f37a51dfd2092ed
~~~

The exact replay payload is embedded in the discrepancy row at the end of
`validation/exhaustion-cases.jsonl`.

## Cause

`validate_candidate_structure` obtains the field with `c.get("invariants")`
and validates it only when the returned value is not `None`. This makes two
different JSON states indistinguishable at the validation branch:

1. the `invariants` field is absent; and
2. the `invariants` field is present with JSON `null`.

Required-field presence catches the first state. Because the key is present in
the second state, the required-field check passes, and the later type check is
skipped. The result conflicts with `candidate-result.schema.json`, where the
field has type `object` and six required Boolean properties.

This is a validator/schema consistency defect. It does not establish that a
null-invariant result satisfies semantic requirements; the campaign stopped at
the structural-validation boundary before grading.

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

The matrix explicitly prunes arbitrary strings, unbounded sizes, arbitrary
nesting, arbitrary graph sizes, and mathematical combinations outside the
declared domains. It is exhaustive only over the recorded finite matrix.

## Execution measurements

~~~text
Planned cases:          10,547
Executed cases:             46
Expected outcomes:          45
Discrepancies:               1
Stopped early:            true
Campaign status:           FAIL
~~~

The first 45 cases behaved as expected. Case 46 was preserved and execution did
not proceed into later domains. No claim is made about the 10,501 unexecuted
cases.

## Determinism and replay

The campaign-specific regression ran the campaign twice in independent
temporary directories. Both runs stopped on the same case with the same replay
payload and produced byte-identical matrix, JSONL, and summary artifacts.

~~~text
runner/exhaustion_campaign.py
22607bf0a92bff1bd253246d01a9c3f9fe0df0e125ad880859f69895fa3092cf

tests/harness_exhaustion_test.py
27d8f55c396bc5b75c0f33ec09c18ffca28a3cf9401b32d1aee303c8a85adf73

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
cd68c70b0911b591ee5df7dd8e0469fa4b32181023447d003624cf879b62efde

validation/exhaustion-summary.json
c2fa36f9941c6c5f9ddadd21a5ddb4ab557859872e397d40f5e37574ae45f7d0
~~~

The focused campaign regression reports:

~~~text
finite exhaustion matrix and first-discrepancy preservation: PASS
~~~

That PASS means the matrix declaration, deterministic stopping behavior, and
failure preservation operate as specified. It does not mean the validator or
exhaustion stage passed.

## Preservation

No fixture, semantic expectation, coverage annotation, interpreter rule, or
previous benchmark report was modified.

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

The pre-exhaustion baseline remains 22/22 regression scripts and 82/82
synthetic benchmark fixtures. The full regression and benchmark reruns were not
performed after the discrepancy because the approved procedure required an
immediate stop. Only the campaign-specific failure-preservation regression was
run afterward.

## Proof boundary

This failure proves one reproducible mismatch between the published
CandidateResult schema and executable structural validator. It does not prove
the behavior of the unexecuted matrix cells, real-world semantic accuracy,
document handling, OCR, perception, general security, or production readiness.

Resuming the matrix requires a separately approved narrow validator correction,
focused regression coverage for present-null versus absent fields, a complete
regression and 82-fixture benchmark run, and then a deterministic restart of
the declared matrix from case 1.
