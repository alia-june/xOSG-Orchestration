# Tilde-context failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after equality-family repair**  
Date: **2026-11-18**

## Approved semantic boundary

The tilde's role is bound to the governing bearer context. In the represented
synthetic cases, Python binds prefix `~` to a bitwise-invert role and geometry
binds infix `~` to a similarity-relation role. Without either context, the
interpreter must not select one of those roles merely from the surface form.

This is not a general Python parser, a general mathematical-notation parser or
a general geometry reasoner.

## Changes

- `SYM-018` now emits `macro_dynamics:bitwise_inversion` and the fixture-governed
  canonical claim `symbol_meaning:BITWISE_INVERT` while retaining prefix fixity,
  operand and Python context.
- `SYM-019` now emits `macro_dynamics:binary_relation` and
  `message:A similar to B` while retaining infix fixity, both operands,
  similarity meaning and geometry context.
- `WB-030`, bare `A ~ B`, remains unresolved.

`tests/tilde_family_test.py` removes and crosses the governing headings. Bare
`~mask`, `GEOMETRY\n~mask`, and `Python\nA ~ B` do not borrow either supported
role. Answer fields, notes, titles and fixture IDs do not influence inference.

## Preservation and validation

All 82 fixtures remain unchanged from v0.2.2. No fixture or coverage annotation
was added, removed or modified.

All eight regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before tilde batch | After tilde batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 61 | 63 |
| Failed | 21 | 19 |
| Pass rate | 74.4% | 76.8% |

Newly passing fixtures: `SYM-018` and `SYM-019`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-021`, `SYM-022`, `SYM-023`, `SYM-024`, `SYM-028`, `SYM-029`,
`SYM-030`, `SYM-031`, `SYM-034`, `SYM-035`, `SYM-036`, `SYM-037`, `SYM-038`,
`WB-003`, `WB-012`, `WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
