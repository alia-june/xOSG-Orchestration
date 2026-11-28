# SSMI Whole-Bearer Validation Harness v0.2.0

Status: DRAFT / TEST HARNESS

Purpose: validate implementations of the Symbol -> Sign -> Message -> Implication architecture using whole-message-bearer fixtures. The harness is implementation-neutral.

## Core rules

1. Preserve the whole bearer before local parsing.
2. Lines above and below are baseline local context when present.
3. Raw observations are immutable.
4. Physical adjacency is not semantic adjacency.
5. Local legend/grammar scope must not leak.
6. Missing evidence must not become observed evidence.
7. Competing hypotheses remain until explicitly resolved/rejected.
8. Every derived conclusion must retain provenance.
9. No-linear-reading-order is valid.
10. Unsupported implications are failures, even if expected conclusions are present.

## CLI

`run_validation.py` now accepts **either** a fixture definition or a candidate-result file and auto-detects the input type.

### Validate a fixture definition

Windows:

    python runner\run_validation.py fixtures\wb-002.json

Portable form:

    python runner/run_validation.py fixtures/wb-002.json

This checks that the fixture has the required structural fields and reports fixture counts. A fixture is a test specification, so it is **not** graded as if it were an interpretation result.

### Grade a candidate result

    python runner/run_validation.py examples/wb001_candidate_good.json
    python runner/run_validation.py examples/wb001_candidate_bad.json

A candidate result must contain `claims`, `unknowns`, `provenance`, and the six required invariant booleans. It is graded against the fixture referenced by its `fixture_id`.

## Exit codes

- `0`: fixture structurally valid, or candidate passes.
- `1`: candidate is structurally valid but fails fixture expectations.
- `2`: malformed JSON, invalid fixture/candidate structure, unknown fixture, missing file, or CLI misuse.

This package tests outputs; it does not implement perception, OCR, NLP, or inference.

## Coverage and gap analysis

Run:

    python runner\analyze_coverage.py

The analyzer reads `coverage/taxonomy.json` and `coverage/fixture-coverage.json`, then writes:

- `coverage/coverage-report.json` — machine-readable summary and per-item status
- `coverage/coverage-report.md` — human-readable gap report
- `coverage/coverage-matrix.csv` — flat matrix for analysis/import

Coverage has two measures:

- **Touched**: at least one fixture exercises the item.
- **Covered**: the configured minimum independent-example threshold is met.

A `THIN` item is represented but below threshold. A `GAP` item has no fixture.
The coverage layer is sidecar metadata and does not change fixture expectations.

## Symbol-depth expansion (v0.2.0)

This release adds 38 clean-input symbol fixtures (`SYM-001`..`SYM-038`) before corruption-first expansion. It deliberately stresses:

- progressive dilation from isolated glyph to adjacent operands, expression, region, whole bearer, related bearer, and external convention;
- same observed form with different context-dependent meanings;
- alternate/defeasible tokenizations;
- operator fixity;
- binder and mode-switch behavior;
- topology modifiers and backreferences;
- target/operand-type dependent resolution;
- operator-nucleus dilation (`∇`, `∇·`, `∇×`);
- attachment semantics; and
- local/bearer-scoped overrides.

`coverage/symbol-families.json` groups related fixtures for metamorphic and progressive-dilation testing.

The symbol 4x4 semantic-cell thresholds are raised from 3 to 8 examples. Run `python runner\analyze_coverage.py` and `python tests\symbol_depth_test.py`.

## v0.2.0 — minimal interpreter baseline

Adds implication-macro-dynamics and uncertainty fixtures plus a narrow rule-based interpreter.

Run one fixture end-to-end:

    python engine/minimal_interpreter.py fixtures/wb-021.json -o candidate.json
    python runner/run_validation.py candidate.json

Run the full synthetic benchmark:

    python engine/benchmark.py

Important: the minimal interpreter consumes the structured bearer text already present in fixtures. It does **not** implement OCR, vision, general NLP, or a complete SSMI reasoning engine. It deliberately ignores fixture expected/forbidden fields during inference. Its benchmark failures are retained as development evidence rather than hidden or patched through answer lookup.
