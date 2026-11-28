# Backreference-context failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after fence-family repair**  
Date: **2026-11-18**

## Approved semantic boundary

A backreference role requires both its declared bearer context and a preceding
applicable referent. The marker is not independently treated as literal payload,
and the prototype does not execute a substitution or regular expression.

## Changes

- `SYM-024` now records `SUB1`, prior symbol `V`, ordinal-backreference dynamics,
  resolved sequence `V V`, backreference meaning and message, plus the declared
  substitution-code context.
- `SYM-037` now records exact run `\1`, prior capture group 1, capture-group-
  backreference dynamics, resolved group reference, regex-backreference meaning
  and message, plus regular-expression context and local-expression dilation.
- Each marker has one exact-span occurrence with a distinct backreference role.
- The source-slice regression verifies that Python string escaping does not
  transform the observed backslash-one text.

Bare markers, reversed reference order and cross-context markers remain
unresolved. The result does not claim a runtime match or substitution. The
focused regression also rejects forged occurrence spans, text, IDs and family
links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All twelve regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before backreference batch | After backreference batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 69 | 71 |
| Failed | 13 | 11 |
| Pass rate | 84.1% | 86.6% |

Newly passing fixtures: `SYM-024` and `SYM-037`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-023`, `SYM-034`, `SYM-035`, `SYM-036`, `SYM-038`, `WB-003`,
`WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
