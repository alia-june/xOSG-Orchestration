# Validation harness loose-and-fuzzy pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The deterministic loose-and-fuzzy campaign completed with 1,492 case rows over
the unchanged 82-fixture synthetic corpus. Of those rows, 1,388 exercised an
applicable mutation or transport variant and 104 were explicitly recorded as
`NOT_APPLICABLE`. The final run produced zero false acceptances and zero false
rejections.

The production benchmark remains 82/82, and all 22 regression scripts pass.
No fixture, semantic expectation, coverage annotation, or interpreter rule was
changed.

## Campaign boundary

The campaign is deliberately implementation-neutral at the CandidateResult
boundary. It exercises the validator with flat candidate projections,
structured interpretation graphs, and serialized JSON transport variants. It
does not fuzz OCR, document parsers, image perception, operating-system
sandboxing, arbitrary Python objects, or unrestricted natural language.

The campaign has these fixed controls:

~~~text
Master seed:          0x53534d49
Case ceiling:         1,492 rows
Fixtures:             82
Benign operators:     8 per fixture
Harmful operators:   10 per fixture
Transport variants:  16 total
~~~

Each row records a deterministic case ID, fixture ID, mutation family,
operator, derived seed, mutation path, before hash, after hash, expected class,
observed exit code, observed pass/fail result, and classification. The replay
file is sorted by the stable fixture and operator construction order.

## Benign representation variations

The eight per-fixture benign operators cover:

- top-level key ordering;
- claims ordering;
- unknown ordering;
- provenance ordering;
- duplicate flat values;
- nonauthoritative extension metadata;
- nonauthoritative extension invariants;
- combined list ordering.

Sixteen transport variants separately cover compact and indented JSON, sorted
and reversed key order, leading and trailing whitespace, LF and CRLF endings,
and supported ASCII-escaped versus UTF-8 Unicode serialization.

These cases test representation tolerance without changing exact semantic
requirements. The campaign does not introduce approximate string matching.

## Harmful semantic and structural mutations

The ten per-fixture harmful operators cover:

- deletion of required claims, provenance, and unknowns;
- insertion of forbidden inferences;
- required-invariant flips;
- claim-to-provenance and provenance-to-claim channel moves;
- exact-string near misses;
- structured evidence mutation;
- structured uncertainty-state mutation.

An operator that has no valid target for a fixture is recorded as
`NOT_APPLICABLE`; it is not counted as a pass and is not silently replaced by a
different mutation.

## Finding and correction

The first complete run exposed three false acceptances:

~~~text
LF-F-SYM-012-structured_state_mutation
LF-F-SYM-017-structured_state_mutation
LF-F-WB-010-structured_state_mutation
~~~

In each case the mutation removed the structured alternatives for an explicitly
enumerated tokenization or reading-order ambiguity while leaving the flat
candidate values and uncertainty assessment in place. The trace inspector
previously required retained alternatives for `CONFLICTED`, but did not bind
explicit tokenization and reading-order candidates to matching structured
alternatives.

The correction is narrow: every candidate value beginning with
`tokenization_candidate:` or `reading_order_candidate:` must now have exactly
one structured alternative with the same value, the same rule ID, and status
`AMBIGUOUS`. General `AMBIGUOUS` or `UNRESOLVED` assessments remain valid without
enumerated alternatives when the rule does not emit explicit alternatives.

Focused regressions remove one or all alternatives, alter the alternative
value, rule ID, or status, and duplicate an alternative. They also preserve a
valid non-enumerated ambiguity case. These are reduced one-condition replay
cases for the discovered defect.

## Final measurements

~~~text
Total case rows:          1,492
Executed cases:           1,388
Not applicable:             104
Benign executed:             672
Harmful executed:            716
Expected outcomes:         1,388
False acceptances:             0
False rejections:              0
Unexpected case IDs:           0
Regression scripts:        22 / 22 PASS
Synthetic benchmark:       82 / 82 PASS
~~~

Two independent complete campaign runs were serialized to temporary
directories. Their JSONL replay files were byte-identical, and their summary
files were byte-identical, before the final artifacts were written.

## Replay artifacts

~~~text
validation/loose-fuzzy-cases.jsonl
98b5945dbf7173ed2b629739a45404fd5adcad9c308f0622a2e9aaa3bd56a2c3

validation/loose-fuzzy-summary.json
1c3c4d034903168ebaff470957d5edfb213b0814dd32e5cf95ceecb03feca044

runner/loose_fuzzy_campaign.py
68a44645a8f509544d7ea14949970013cfb9162c9bb92038e2b99466eceea754

tests/harness_loose_fuzzy_test.py
0861fe8eb87f86cde7b6614ff85daf2f164135bac28f3aa878cac507e1ace207
~~~

The three initial false-acceptance specimens remain in
`validation/loose-fuzzy-failures/` as before-state evidence. The successful
rerun generated no new retained failures and did not delete or rewrite those
specimens:

~~~text
LF-F-SYM-012-structured_state_mutation.json
4ef8fd4c58d6115e6805a1c46127b7988cd1a397abd7024da9058f3cbdf0e5da

LF-F-SYM-017-structured_state_mutation.json
e51037e59fa46705368e44557e58c992ff2d836c085831e94d5802f8532bd25a

LF-F-WB-010-structured_state_mutation.json
cf63b5efa3e02c8622b226f87c3ed215d788bcee059606eff8a0b356d5571b87
~~~

## Preservation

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

The validator gained a pure in-memory evaluation function so the campaign and
CLI grading path share the same logic. The CLI remains the independent route
used by the transport cases.

## Proof boundary

This pass demonstrates the stated outcomes only for the declared deterministic
operators, seed, corpus, validator, interpreter output, and transport variants.
It is not randomized or exhaustive, and it does not prove the absence of other
false acceptances or false rejections. It does not establish document support,
OCR, visual perception, unrestricted natural-language interpretation,
real-world semantic accuracy, security against all hostile inputs, or
production readiness.

The finite-matrix exhaustion pass remains pending and separately gated. New
semantic fixtures remain deferred until that pass is completed and reviewed.
