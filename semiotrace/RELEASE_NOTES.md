# SemioTrace v0.2.4

Status: provenance-bounded synthetic-text interpretation prototype with
optional lexical-evidence augmentation.

## Added

- Integrated `ssmi.lexical-evidence/0.1` as an optional post-interpretation
  stage.
- Added repeatable `--lexical-evidence` CLI input with atomic output behavior.
- Added Draft 2020-12 envelope and lexical-result schemas.
- Added eight separate synthetic integration cases: six accepted states and
  two required adversarial rejections.
- Added 19 adapter unit tests plus end-to-end integration, CLI atomicity,
  schema-resolution and corpus-boundary tests.
- Added SemioTrace branding while retaining the compatibility engine identifier
  family `semantic-symbol-interpreter/0.2.4`.

## Preserved

- The inherited 94 fixture files are byte-identical to v0.2.3.
- The original 82-fixture SYM/WB corpus remains green.
- The 12 NFX fixtures remain a locked failing diagnostic corpus.
- CandidateResult top-level fields and flat projections remain compatible.
- Fixture answers remain isolated from interpreter inputs.
- The source bearer, observations, occurrences, history and existing claims are
  unchanged by lexical augmentation.

## Lexical authority boundary

Every accepted result enforces:

```text
authority_effect = NONE
meaning_selected = false
execution_allowed = false
score_semantics = ordering_only_not_probability
```

Collisions remain ambiguous alternatives; conflicts require at least two
supported alternatives; not-applicable and unresolved remain separate states.
No lexical definition becomes a claim.

## Validation

- All inherited test scripts pass after the explicit successor version update.
- The deterministic loose/fuzzy campaign retains 1,492 rows, zero false
  acceptances and zero false rejections. Candidate hashes were regenerated
  because the recorded engine version changed to 0.2.4.
- Adapter and integration tests pass over all eight lexical cases.
- Clean-archive path, hash and extracted-test verification is recorded in
  `validation/lexical-integration-report.md`.

## Capability boundary

This release consumes supplied synthetic text and caller-supplied evidence. It
does not perform OCR, document extraction, image/audio/tactile perception, live
lexical lookup, source authentication, automatic word-sense selection, general
NLP, device control, external action or independent attestation. It does not
yet derive new sign, message or implication claims from lexical records.
