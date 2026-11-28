# Validation harness loose-and-fuzzy pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The deterministic loose-and-fuzzy campaign completed with 1,492 case rows over
the explicitly bounded original 82-fixture synthetic corpus. Of those rows, 1,388 exercised an
applicable mutation or transport variant and 104 were explicitly recorded as
`NOT_APPLICABLE`. The final run produced zero false acceptances and zero false
rejections.

The immutable benchmark remains 82/82, the expanded diagnostic benchmark
retains its locked 0/12 baseline, and all 25 regression scripts pass.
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
Campaign version:       1.1
Master seed:          0x53534d49
Case ceiling:         1,492 rows
Fixture scope:        immutable_original_corpus
Fixtures:             82
Excluded prefixes:   NFX-
Benign operators:     8 per fixture
Harmful operators:   10 per fixture
Transport variants:  16 total
~~~

## Fixture ownership boundary

The original campaign and its 1,492-row ceiling were finalized against the 82
fixtures that preceded the new semantic-fixture tranche. Campaign version 1.1
makes that ownership executable by excluding fixture IDs beginning with
`NFX-` by default.

The 12 new fixtures remain owned by the separately locked expanded benchmark.
A declaration-only sizing check establishes the cumulative loose/fuzzy size
without executing or publishing that expanded campaign:

~~~text
Original scope:    82 fixtures, 1,492 rows
Cumulative scope:  94 fixtures, 1,708 rows
Difference:        12 fixtures,   216 rows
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
Regression scripts:        25 / 25 PASS
Immutable benchmark:       82 / 82 PASS
Expanded NFX successes:     0 / 12 (locked diagnostic failures preserved)
~~~

Two independent complete campaign runs were serialized to temporary
directories. Their JSONL replay files were byte-identical, and their summary
files were byte-identical, before the final artifacts were written.

## Replay artifacts

~~~text
validation/loose-fuzzy-cases.jsonl
98b5945dbf7173ed2b629739a45404fd5adcad9c308f0622a2e9aaa3bd56a2c3

validation/loose-fuzzy-summary.json
bae6e824fd397c9b62d37203ab3e161108e6e91e8ea82fcf1e3e3e25b2c44384

runner/loose_fuzzy_campaign.py
f38b852770d682504288f1596d73fe557249db6dab7b6e8b3289649e76d8aeff

tests/harness_loose_fuzzy_test.py
a2ce7c45c4e322f713d8dcc61bdc0f9474eda60253e2633f4c749bf5f4dd9bf2
~~~

The prior finalized v1.0 report and machine artifacts are preserved unchanged,
with a SHA-256 manifest, under
`validation/loose-fuzzy-history/final-v1.0-original-82/`.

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

The separately bounded 10,547-case finite-matrix exhaustion pass is complete
and remains owned by the same immutable 82-fixture corpus. The 12 new semantic
fixtures remain locked diagnostic failures; neither campaign overclaims support
for them or for real-world perception.
