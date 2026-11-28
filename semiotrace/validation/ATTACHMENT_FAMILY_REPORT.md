# Typed superscript-attachment failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after filled-circle repair**  
Date: **2026-11-18**

## Approved semantic boundary

The attachment form alone does not determine its operation. Its role is bound
jointly by its source form, declared bearer context and target semantic type. In
the represented synthetic cases, superscript `T` on a matrix denotes transpose,
superscript `-1` on a scalar denotes multiplicative inverse, and the same `-1`
surface form on a function denotes inverse function.

This is not a general mathematical parser, type inference engine or evaluator.

## Changes

- `SYM-028` now records base `A`, superscript-T operation attachment, matrix
  target type, global-structure-transform dynamics, transpose meaning and
  message, plus the declared linear-algebra context.
- `SYM-029` now records base `x`, superscript-minus-one attachment, scalar target
  type, multiplicative-inverse dynamics and meaning, plus arithmetic context.
- `SYM-030` now records base `f`, the same superscript-minus-one surface form,
  function target type, inverse-function dynamics and meaning, plus function-
  theory context.
- Each attachment has one exact-span structured occurrence. The `SYM-029` and
  `SYM-030` occurrences preserve their identical text but have different roles.

Bare `Aᵀ`, `x⁻¹`, and `f⁻¹` remain unresolved. Crossed target/context controls—
including arithmetic `f⁻¹`, functions `x⁻¹`, and arithmetic `Aᵀ`—also remain
unresolved. The focused regression rejects forged occurrence spans, text, IDs
and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All ten regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before attachment batch | After attachment batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 65 | 68 |
| Failed | 17 | 14 |
| Pass rate | 79.3% | 82.9% |

Newly passing fixtures: `SYM-028`, `SYM-029`, and `SYM-030`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-023`, `SYM-024`, `SYM-031`, `SYM-034`, `SYM-035`, `SYM-036`,
`SYM-037`, `SYM-038`, `WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
