# New fixture design report

Status: **LOCKED FOR DIAGNOSTIC BASELINE**  
Date: **2026-11-19**

The first post-assurance tranche adds 12 synthetic fixtures in six adversarial
pairs: temporal supersession, scrolling completeness, reading-order conflict,
generated reconstruction provenance, alarm-condition satisfaction, and related-
bearer revocation.

The original 82 fixture files remain the immutable original corpus. Their prior
aggregate evidence hash is:

~~~text
938eb1c435b15640bd452fa4dedcde80d3a4a4bdf98832cc57aef9f8d4bb1874
~~~

Acceptance thresholds were declared before interpreter execution: 12/12
structurally valid fixtures, 12 distinct IDs, six independent pairs, every new
fixture containing forbidden or required-uncertainty evidence, valid coverage
annotations, 82/82 preservation on the original corpus, and eventual 12/12 new
fixture interpreter acceptance. Expectations are now locked and must not be
rewritten to match the unchanged engine.

These fixtures represent supplied synthetic text or text sequences only. They
make no claim of document, OCR, image, color, tactile, audio, light/flash, or
real-world perception support.

## Locked diagnostic baseline

The unchanged interpreter was run only after fixture expectations and coverage
annotations were locked.

~~~text
Original corpus:       82 / 82 PASS
New fixture baseline:   0 / 12 PASS
New fixture failures:  12 / 12 preserved
~~~

All 12 new failures are recorded in `validation/new-fixture-baseline.json` and
`validation/new-fixture-baseline.md`. Expectations were not changed to recover
passes, and no interpreter rule was added.

The red baseline demonstrates that the new pairs exercise behavior not already
implemented by the unchanged rule set; it is not evidence that the fixtures are
wrong. Interpreter acceptance remains gated at 12/12.

## Coverage result

The registry and reports now contain 94 fixtures. Synthetic temporal,
stateful-display, scrolling, reading-order dependency, generated reconstruction,
and related-bearer coverage increased. Real-source, document, tactile, audio,
color, light/flash, multimodal, and visual-corruption gaps remain explicitly
open.

## Regression compatibility stop

The complete regression run stopped at `tests/benchmark_corpus_test.py`. That
test globs the expanded fixture directory while asserting an exact fixture
count of 82. It therefore fails at:

~~~text
assert report['fixture_count']==82
~~~

The preceding attachment, backreference, and benchmark-contract tests passed.
The corpus test was not modified because this tranche did not authorize changes
to existing regression ownership. The remaining tests were not represented as
having run after the stop.

Resolving this requires a separate decision: keep the corpus regression scoped
to the immutable original 82 and add a distinct 94-fixture integration test, or
redefine the existing test as the cumulative corpus contract.

## Benchmark compatibility correction result

The approved ownership split now passes:

~~~text
benchmark immutable 82-fixture corpus rows and report agreement: PASS
expanded 94-fixture identities and locked 0/12 diagnostic baseline: PASS
~~~

The expanded test requires exact row agreement with the locked JSON baseline;
none of the 12 failures is skipped or converted to success.

The subsequent full-suite run reached a second compatibility stop at
`tests/coverage_test.py`, which still asserts `fixture_count == 82` even though
the coverage registry and analyzer are cumulative and now correctly contain 94
fixtures. That test was not modified under the benchmark-only approval. Tests
through `circle_family_test.py` passed; the remaining suite was not claimed
after the stop.

## Coverage compatibility correction result

The cumulative coverage test now passes with 94 fixture/annotation identities,
the intended synthetic coverage gains, and explicit assertions that unsupported
real-world, document, tactile, audio, color, and light/flash cells remain gaps.

The next full-suite run reached `tests/harness_exhaustion_test.py`. The completed
Stage 5 campaign was declared over the immutable original 82 fixtures at 10,547
cases, but `build_specs()` currently globs every fixture in the directory. With
the 12 NFX fixtures present it constructs 11,312 cases instead. That silently
changes a completed, hash-verified assurance matrix and invalidates the test's
fixed 10,547-case assertion. No exhaustion ownership change was made under the
coverage-only approval.
