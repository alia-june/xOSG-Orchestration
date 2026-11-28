# SemioTrace v0.2.4 lexical integration report

Recorded: **2026-11-28**  
Engine: **semantic-symbol-interpreter/0.2.4**  
Result: **PASS**

## Scope

This report covers the isolated integration of the validated
`ssmi.lexical-evidence/0.1` adapter as an optional stage after SemioTrace's base
whole-bearer interpretation completes. The integration uses synthetic text and
caller-supplied invented lexical records. It performs no perception, corpus
retrieval, meaning selection or action.

## Source preservation

- All **94 inherited fixtures** are byte-identical to v0.2.3.
- Fixture aggregate SHA-256 remains
  `2f20fd2f442783b49dc794f5e2a877a23f1c776273dc2ce5be5b70a56391c95a`.
- `release_v0_2_3` was not modified.
- The standalone adapter package was not modified.
- The eight lexical cases remain outside `fixtures/` and therefore do not
  alter benchmark ownership or counts.

## Test result

```text
Successor test scripts: 30 / 30 PASS
Inherited scripts:      25 / 25 PASS
New integration scripts: 5 / 5 PASS
Adapter unit tests:     19 / 19 PASS
```

The successor scripts cover correctness, benchmark branches, hardening,
loose/fuzzy mutation, bounded exhaustion, coverage, prototype contracts,
occurrence/history integrity, symbol families, adapter contracts, integrated
statuses, schema resolution, CLI atomicity and corpus separation.

## Benchmark boundary

| Corpus | Passed | Failed | Result |
| --- | ---: | ---: | --- |
| Original SYM + WB | 82 | 0 | 100% green |
| Locked NFX | 0 | 12 | 12 diagnostic failures preserved |
| Combined view | 82 | 12 | 87.2% |

The release does not claim that the NFX cases pass. Their failure state remains
locked evidence rather than being hidden or normalized away.

## Integration cases

| Case | Required outcome | Observed outcome |
| --- | --- | --- |
| LEXINT-001 single record | Accept | `AVAILABLE` |
| LEXINT-002 collision | Accept | `COLLISION` and `AMBIGUOUS`; two alternatives |
| LEXINT-003 explicit conflict | Accept | `CONFLICTED`; two conflicted alternatives |
| LEXINT-004 non-lexical target | Accept | `NOT_APPLICABLE` retained as applicability truth state |
| LEXINT-005 no records | Accept | `UNRESOLVED` with exact source region |
| LEXINT-006 partial evidence | Accept | One record plus one exact unresolved region |
| LEXINT-007 forged authority | Reject | Exit 2, `authority_effect_violation` |
| LEXINT-008 bad source text | Reject | Exit 2, `target_span_text_mismatch` |

## Preserved integration invariants

- Base interpretation completes before envelope loading.
- The adapter deep-copies rather than mutating caller inputs.
- Bearer, bearer digest, observations, occurrences and history remain intact.
- Existing claims remain unchanged.
- No lexical definition is added to `claims`.
- Repeating one envelope is idempotent.
- Different valid envelopes append in supplied order.
- A later invalid envelope produces no partial output file.
- CLI stdout and file results agree.
- Every accepted CandidateResult passes the existing trace inspector.
- `authority_effect` remains `NONE`.
- `meaning_selected` and `execution_allowed` remain false.
- Scores remain ordering signals, not probabilities.

## Assurance campaigns

The deterministic loose/fuzzy campaign remains:

```text
Rows:              1,492
Executed:          1,388
Not applicable:      104
False acceptances:      0
False rejections:       0
Status:              PASS
```

All CandidateResult hashes in its replay JSONL were regenerated because the
recorded engine version changed from 0.2.3 to 0.2.4. Case IDs,
classifications, exit behavior and the summary did not change.

The bounded exhaustion campaign remains:

```text
Planned:       10,547
Executed:      10,547
Discrepancies:      0
Status:          PASS
```

## Archive validation

The versioned ZIP was extracted into a new temporary directory and treated as
the product rather than trusting the working tree:

```text
Archive members:             281
Manifest payload files:      280
Path-safety check:           PASS
Manifest path-set check:     PASS
Payload byte-size checks:    PASS
Payload SHA-256 checks:      PASS
Extracted test scripts:      30 / 30 PASS
```

The ZIP's own byte size and SHA-256 are reported outside the ZIP. An archive
cannot contain its own stable hash without changing that hash.

## Schema result

The envelope, lexical-result and integrated CandidateResult schemas validate
under Draft 2020-12. Forged authority fails the envelope schema. Source-span
mismatch remains schema-valid by design because exact equality with another
document is a runtime relationship; the adapter rejects it.

## Proof boundary

This report establishes only deterministic local behavior over the recorded
synthetic contracts. It does not establish that a lexical definition is true,
that a provider is authentic, that an ordering identifies intended meaning, or
that SemioTrace can perceive or understand real documents. It provides no
safety, legal, operational or execution authority.
