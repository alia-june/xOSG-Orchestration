# Context-bound structural-marker failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after legend-scope repair**  
Date: **2026-11-18**

## Approved semantic boundary

A structural marker role requires the exact represented attachment geometry and
declared context. Isolated, altered or crossed forms do not inherit branch or
no-connect meaning.

This is not general ASCII-tree parsing, schematic analysis, electrical
connectivity inference, OCR or perception.

## Changes

- `SYM-009` now records the exact `|-` run, compound and split tokenization
  candidates, branch-relation macro-dynamics, ASCII-branch meaning, child/root
  message, tree context and regional dilation.
- Both tokenization candidates remain structured alternatives.
- One exact-span `|-` occurrence is retained with ASCII-tree-branch role.
- `SYM-034` now records the raw `X`, represented `PIN 3` attachment target,
  intentional-disconnection dynamics, no-connect meaning, supported message and
  implication, plus declared schematic context.
- One exact-span `X` occurrence is retained with no-connect-marker role.
- The no-connect implication depends on emitted message/sign evidence as well as
  source evidence.

Missing-root, altered-branch, bare-X, reversed-target and wrong-context controls
remain unresolved. Forbidden pipeline and error-marker readings are absent. The
focused regression rejects forged occurrence spans, text, IDs and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All sixteen regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before marker tranche | After marker tranche |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 75 | 77 |
| Failed | 7 | 5 |
| Pass rate | 91.5% | 93.9% |

Newly passing fixtures: `SYM-009` and `SYM-034`.

Previously passing regressions: **none**.

## Remaining failures

`WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
