# Legend-scope failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after declared-convention repair**  
Date: **2026-11-18**

## Approved semantic boundary

The legend governs only the exact supplied related-bearer or whole-bearer
arrangement. Legend keys and resolved occurrences retain separate identities.
No universal triangle or star meaning is inferred.

The source is supplied text. The prototype does not discover physical bearers,
perform OCR or vision, or establish general regional-containment semantics.

## Changes

- `SYM-035` now records the triangle occurrence on declared bearer A, the
  matching legend binding on declared bearer B, their explicit `legend_for`
  relationship, cross-bearer resolution dynamics, caution meaning/message,
  bearer-set scope and related-bearer dilation.
- `SYM-038` now records the high-priority star legend, distant task occurrence,
  bearer-scoped-binding dynamics, whole-bearer scope, high-priority meaning and
  Task A message, plus declared whole-bearer context and dilation.
- Each result contains two exact-span structured occurrences: a legend key and a
  resolved use. Each pair shares a family candidate but retains separate roles.

Missing occurrence, missing legend, missing related-bearer separator and altered
task arrangements do not produce the exact resolved meanings/messages. Existing
local and conflicting legend regressions remain passing. Forged occurrence
spans, text, IDs and family links are rejected.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All fifteen regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before legend tranche | After legend tranche |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 73 | 75 |
| Failed | 9 | 7 |
| Pass rate | 89.0% | 91.5% |

Newly passing fixtures: `SYM-035` and `SYM-038`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-034`, `WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
