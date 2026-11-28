# Fence-family failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after typed-attachment repair**  
Date: **2026-11-18**

## Approved semantic boundary

Single and double fence forms can belong to one structural family without
denoting the same operation. The represented form, enclosure and context retain
distinct bound roles: `|x|` is an absolute-value fence and `‖v‖` is a norm fence.

This is not a general mathematical parser and performs no absolute-value or norm
evaluation.

## Changes

- `SYM-031` now records the single fence, double fence, shared `FENCE` family,
  different surface forms, absolute-value-fence meaning, norm-fence meaning and
  declared norms context.
- The result contains four exact-span structured occurrences: two ASCII fence
  glyphs surrounding `x` and two double-fence glyphs surrounding `v`.
- All four occurrences reference one family candidate while retaining separate
  left/right and absolute-value/norm roles.
- The result does not emit `symbol_meaning:SAME_OPERATION_UNCONDITIONALLY`.
- `SYM-007`, the existing `|x|` absolute-value control, remains passing.

Bare `‖v‖`, norms-context `‖v‖` without the represented comparison, and an
altered `‖x‖   |v|` pairing remain unresolved. The focused regression rejects
forged occurrence spans, source text, IDs and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All eleven regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before fence batch | After fence batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 68 | 69 |
| Failed | 14 | 13 |
| Pass rate | 82.9% | 84.1% |

Newly passing fixture: `SYM-031`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-023`, `SYM-024`, `SYM-034`, `SYM-035`, `SYM-036`, `SYM-037`,
`SYM-038`, `WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
