# Bounded whole-bearer composition failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after structural-marker repair**  
Date: **2026-11-18**

## Approved semantic boundary

The five rules in this batch recognize only the complete supplied synthetic
bearer arrangements. Bearer kind, declared completeness, source segmentation,
case, region labels, blank-line grouping and literal content remain evidence.
Fixture IDs and answer fields are not inference inputs.

This is not general spatial reasoning, region discovery, document linking,
legend parsing, natural-language interpretation, OCR, perception or
operational-priority inference.

## Changes

- `WB-003` now preserves the distant `EXIT`, upward arrow and `DOOR` elements as
  one supplied directional assembly. The arrow has one exact-span occurrence
  linked to the up-arrow symbol family. The forbidden independent-arrow reading
  remains absent.
- `WB-012` now preserves the `STATUS` and `FORMULA` regions separately. The two
  uppercase `X` occurrences share one symbol family, while lowercase formula
  `x` has a distinct occurrence, role and family. The `CLOSED` legend binds only
  within `STATUS`; it does not leak into the formula.
- `WB-013` now preserves both members of the `COMPLETE_AS_SET` multi-bearer
  source, represents the explicit reverse-side continuation, emits the hazard
  and respirator messages, and records a protective-action implication that
  depends on message evidence. Bearer A is not treated as a complete warning by
  itself.
- `WB-014` now retains navigation, truck restriction and speed as three
  independent message groups and messages on one bearer. It does not impose a
  one-bearer/one-message cardinality.
- `WB-019` now separates the explicitly described logo salience from the
  operational priority of the pressure warning and prohibition. It does not
  infer that the largest element is operationally most important.

Incomplete, altered-kind, altered-case, missing-region, missing-line and
missing-group-boundary controls do not activate the complete rules. The focused
regression also rejects poisoned answer metadata, fixture-ID dependence, and
forged occurrence spans, text, IDs and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All seventeen regression scripts passed. The targeted coverage check passed.
No coverage threshold regressed.

| Result | Before composition tranche | After composition tranche |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 77 | 82 |
| Failed | 5 | 0 |
| Pass rate | 93.9% | 100.0% |

Newly passing fixtures: `WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

Previously passing regressions: **none**.

Remaining fixture failures: **none**.

The coverage matrix still records thin or uncovered bearer, temporal,
corruption, provenance, source-realism and modality areas. Therefore 82/82 means
the minimal interpreter satisfies this supplied synthetic fixture suite; it is
not evidence of comprehensive domain coverage or real-world perception
accuracy.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
