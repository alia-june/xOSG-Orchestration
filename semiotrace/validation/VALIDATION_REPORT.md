# Semantic Symbol Interpreter v0.2.2 validation report

Date: 2026-11-18. Scope: approved local occurrence-identity and history-
preservation increment over the preserved v0.2.1 synthetic-text prototype.

## Source and preservation

The v0.2.2 tree was copied from `work/release_v0_2_1`; all 119 copied files
matched their v0.2.1 counterparts by relative path and SHA-256 before edits.
The existing v0.1.3/v0.2.0 provenance materials remain unchanged. The eight new
fixtures are additive; the 74 v0.2.1 fixture files were not edited.

## Contract changes

`interpretation.occurrences` now records individual source occurrences with
exact segment/start/end spans, text, role, normalized family link, rule,
dependencies, completeness and observed status. IDs are deterministically
derived from the exact span, text and role. Repeated surface forms are not
collapsed merely because the legacy claim projection is de-duplicated.

`interpretation.history` now records explicit observed-current,
observed-superseded and observed-proposed states. Supersession links retain prior
entries; only one effective state is permitted per rule. The interpreter applies
history only to its declared synthetic correction forms. Conflicting proposals
remain non-effective alternatives, and a quoted correction example creates no
history record.

The legacy `CandidateResult` fields and grading model remain compatible.

## Fixtures and coverage

Eight adversarial fixtures were added:

- WB-037: repeated identical glyphs at separate spans
- WB-038: identical text with different local roles
- WB-039: operative versus quoted occurrence
- WB-040: shared normalized family with distinct panel occurrences
- WB-041: sequential explicit corrections
- WB-042: conflicting proposed replacements
- WB-043: descriptive correction syntax must not apply
- WB-044: explicit replacement with retained superseded state

The corpus now has 82 fixtures. AF-007 and AF-009 each have five independently
annotated fixtures against a threshold of four. All semantic-cell, failure-class,
uncertainty-state, symbol-depth and symbol-dilation targets are covered at their
configured thresholds. Other gaps remain visible in the generated coverage
reports and were not expanded in this increment.

## Regression and benchmark result

The six packaged regression scripts pass:

- tests/self_test.py
- tests/coverage_test.py
- tests/symbol_depth_test.py
- tests/minimal_engine_test.py
- tests/prototype_contract_test.py
- tests/occurrence_history_test.py

The targeted coverage command also passes. The benchmark result is 57/82
(69.5%), with 25 retained failures. Compared with v0.2.1:

- all 48 previously passing fixtures still pass;
- no previously passing fixture regressed;
- WB-007 changed from failing to passing;
- all eight new fixtures pass.

Remaining failures:

`SYM-009`, `SYM-013`, `SYM-014`, `SYM-015`, `SYM-016`, `SYM-018`, `SYM-019`,
`SYM-021`, `SYM-022`, `SYM-023`, `SYM-024`, `SYM-028`, `SYM-029`, `SYM-030`,
`SYM-031`, `SYM-034`, `SYM-035`, `SYM-036`, `SYM-037`, `SYM-038`, `WB-003`,
`WB-012`, `WB-013`, `WB-014`, and `WB-019`.

## Proof boundary

The tests establish bounded behavior for the represented synthetic forms,
source/graph integrity checks, answer-field isolation and compatibility with the
existing harness. They do not establish general occurrence recognition, general
edit-history reconstruction, semantic truth, real-world accuracy, OCR, vision,
general NLP, multimodal perception, device control or independent attestation.

The optional `jsonschema` package was not installed on the verification host.
The JSON schemas were parsed as JSON and their required v0.2.2 fields were
asserted by the standard-library regression suite; runtime contract integrity is
also checked directly by `engine.trace.inspect_result`.
