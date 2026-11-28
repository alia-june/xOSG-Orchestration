# Declared-convention failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after scoped mode-indicator repair**  
Date: **2026-11-18**

## Approved semantic boundary

`CONVENTION: arithmetic` is observed bearer content. It can govern the bounded
interpretation represented by the fixture, but it does not prove independent
authority, universal adoption, external retrieval or semantic truth. The engine
does not calculate the factorial.

## Changes

- `SYM-036` now records the raw exclamation symbol, postfix fixity, factorial-
  operation dynamics, factorial meaning, external-convention dilation and the
  declared arithmetic-convention context.
- One exact-span exclamation occurrence is retained with the role
  `postfix_factorial_under_declared_convention`.
- `SYM-011`, the existing local-expression `5!` control, remains passing.
- No value such as `120` is emitted, and no convention authority or retrieval is
  asserted.

Wrong-convention, wrong-fixity and missing-expression cases remain unresolved.
The focused regression also rejects forged occurrence spans, source text, IDs
and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All fourteen regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before convention batch | After convention batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 72 | 73 |
| Failed | 10 | 9 |
| Pass rate | 87.8% | 89.0% |

Newly passing fixture: `SYM-036`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-034`, `SYM-035`, `SYM-038`, `WB-003`, `WB-012`, `WB-013`,
`WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
