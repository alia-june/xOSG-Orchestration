# Filled-circle context failure-hunt batch

Status: **PASS**  
Working version: **0.2.3**  
Baseline stage: **after tilde-family repair**  
Date: **2026-11-18**

## Approved semantic boundary

The filled circle's role is bound to the represented bearer context. A dot at
the declared three-conductor schematic junction is interpreted as a junction. A
dot at the start of a line in the declared list bearer is interpreted as a
bullet. The glyph does not acquire either role globally.

This prototype consumes supplied synthetic text. It does not perceive a diagram,
perform OCR, establish arbitrary electrical connectivity or parse general lists.

## Changes

- `SYM-021` now emits the observed filled circle, three-conductor contact,
  topology-merge macro-dynamics, junction meaning, junction message and declared
  schematic context.
- `SYM-022` now emits the observed filled circle, line-prefix position,
  list-item-marker macro-dynamics, bullet meaning, list-membership message and
  declared list context.
- The schematic result has one exact-span occurrence with junction role.
- The list result has two separate exact-span occurrence records. Both reference
  one normalized `raw_symbol:●` family candidate, while the legacy flat claim
  remains de-duplicated.

Bare `●`, schematic-shaped text under a `LIST` heading, and list-shaped text
under a `SCHEMATIC` heading remain unresolved. The focused regression also
rejects forged occurrence spans, text, IDs and family links.

## Preservation and validation

All 82 fixtures remain byte-identical to v0.2.2. No fixture or coverage
annotation was added, removed or modified.

All nine regression scripts passed. The targeted coverage check passed. No
coverage threshold regressed.

| Result | Before circle batch | After circle batch |
|---|---:|---:|
| Fixtures | 82 | 82 |
| Passed | 63 | 65 |
| Failed | 19 | 17 |
| Pass rate | 76.8% | 79.3% |

Newly passing fixtures: `SYM-021` and `SYM-022`.

Previously passing regressions: **none**.

## Remaining failures

`SYM-009`, `SYM-023`, `SYM-024`, `SYM-028`, `SYM-029`, `SYM-030`, `SYM-031`,
`SYM-034`, `SYM-035`, `SYM-036`, `SYM-037`, `SYM-038`, `WB-003`, `WB-012`,
`WB-013`, `WB-014`, and `WB-019`.

This working increment has not been packaged, committed, pushed, published or
merged. The completed v0.2.2 artifacts remain unchanged.
