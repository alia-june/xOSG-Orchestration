# Scoped mode-indicator failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after backreference-family repair**  
Date: **2026-11-18**

## Approved semantic boundary

The marker is interpreted only inside the exact declared synthetic mode-control
fixture, before its governed symbols, and with an explicit end-word scope. It is
not a payload character and does not establish a world fact.

The `BRAILLE_MODE_FIXTURE` label is fixture data. This batch does not implement
or independently verify real Braille decoding, translation, visual recognition
or tactile perception.

## Changes

- `SYM-023` now records the raw marker, governed symbols `a b`, interpretation-
  mode-switch dynamics, end-word scope, mode-indicator meaning, decoding message,
  scope-termination implication and declared mode-control context.
- One exact-span marker occurrence is retained with the role
  `scoped_interpretation_mode_switch`.
- The implication has a structured dependency on the emitted message as well as
  source evidence.
- `WB-036`, the existing literal-mode control, remains passing and retains
  `world_truth:NOT_APPLICABLE` rather than asserting a world fact.

Bare, reversed, unscoped and wrong-context marker forms remain unresolved. The
focused regression also rejects forged occurrence spans, source text, IDs and
family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All thirteen regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before mode batch | After mode batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 71 | 72 |
| Failed | 11 | 10 |
| Pass rate | 86.6% | 87.8% |

Newly passing fixture: `SYM-023`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-034`, `SYM-035`, `SYM-036`, `SYM-038`, `WB-003`, `WB-012`,
`WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
