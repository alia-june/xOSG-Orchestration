# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at fifth discrepancy after four corrections**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The declared finite matrix remains 10,547 cases under the 12,000-case ceiling.
Four independently approved corrections now pass their focused tests:

1. CandidateResult `invariants` rejects present null/non-object values;
2. fixture `expected` rejects present null/non-object values;
3. optional fixture `title` enforces its published string type;
4. structured semantic `level` enforces the five-value string enum across
   candidates, assessments, alternatives, and provenance records.

After the fourth correction, all 23 regression scripts passed and the benchmark
remained 82/82. The unchanged matrix restarted from case 1, completed 10,393
expected outcomes, and stopped at case 10,394 when a structured interpretation
without its required `schema_version` was accepted.

No interpretation-root required-field correction was made. Stage 5 remains
incomplete.

## Current discrepancy

~~~text
Case ID:             EX-GRAPH-PRESENCE-interpretation-schema_version
Domain:              structured_required_presence
Expected exit code:  2 (structural error)
Actual exit code:    0 (accepted and graded pass)
Payload SHA-256:     d216bf628fc40a9b620670117b675edc56471987dbe51d4f0a0b5155a81b30db
~~~

The full CandidateResult is embedded in the final row of
`validation/exhaustion-cases.jsonl`. Its `interpretation` object is otherwise a
normal engine result but has no `schema_version` key.

## Current cause

`interpretation.schema.json` lists `schema_version` as required and constrains
its value to the constant `"1.0"`. The executable validator invokes the trace
inspector for structured results, but neither the inspector nor
`validate_candidate_structure` currently enforces presence of the complete
interpretation-root required set. The missing metadata key therefore does not
affect source spans, graph dependencies, projections, uncertainty, or grading,
and the malformed structured extension is accepted.

This is a root required-field validation gap. It is distinct from the corrected
node-level enum gap.

## Corrections completed before this restart

The corrected contracts now cover:

- absent versus present-null CandidateResult invariant containers;
- absent versus present-null fixture expectation objects;
- optional title string typing without an invented minimum length;
- non-string and out-of-enum semantic levels across all four structured node
  collections;
- value-to-level semantic mismatch rejection after enum validation.

Validation before restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

## Archived failure evidence

Four previous complete FAIL states are preserved at:

~~~text
validation/exhaustion-history/EX-CAND-TYPE-invariants-null/
validation/exhaustion-history/EX-FIX-TYPE-expected-null/
validation/exhaustion-history/EX-FIX-TYPE-title-array/
validation/exhaustion-history/EX-GRAPH-LEVEL-ANALYSIS-null/
~~~

Each directory contains its original report, matrix, case stream, summary, and
hash manifest. The current case-10,394 evidence remains in the primary outputs.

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
Executed cases:         10,394
Expected outcomes:      10,393
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:           153
~~~

This restart completed all earlier scalar/container, channel-placement,
duplicate/order, invariant, uncertainty, structured-level, source-span, and
dependency cases that precede the structured required-presence domain. No claim
is made about the remaining 153 cells.

## Current artifacts

~~~text
runner/run_validation.py
fae2eec766dec6580ab459e4bff023bd2eecffa1989ecac7e53ac45d42be2300

tests/harness_hardening_test.py
190e4ba2411d962f7fa0b01bac88345d897c0b4fdfa923c48b3826799ac4a875

tests/harness_exhaustion_test.py
80d7d2c7bf0c2d1e285466a6c435e4ec2a54257c5bab05e97d4af4df5a1c8236

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
97ce83000bfbe11b2b7780015b771216a4ff78be5f7c5f5e5309dfb05cc587e8

validation/exhaustion-summary.json
14f0425d1fdcb37c5edb6966a330e8bed25d3a64bd5aa4eaaaa9b666f5ca96e1
~~~

Focused evidence regression:

~~~text
finite exhaustion matrix, four corrections, and schema-version stop preservation: PASS
~~~

That PASS verifies the four corrections and current replay preservation. It
does not mean the structured required-presence domain or Stage 5 passed.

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

This restart establishes four bounded corrections and one reproducible
interpretation-root required-field mismatch. It does not establish the final
153 cells, arbitrary graph states, real-world semantic accuracy, document
handling, OCR, perception, general security, or production readiness.

Resuming requires a separately approved interpretation-root required-presence
correction, focused regressions, the full regression and benchmark gates, and a
restart of the unchanged matrix from case 1.
