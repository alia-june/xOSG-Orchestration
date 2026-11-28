# SemioTrace architecture

SemioTrace studies how preserved evidence can support candidate
interpretations without converting those candidates into observations, truth
or authority. Its defining rule is to preserve the **whole bearer** before
interpreting a part of it.

v0.2.4 combines two bounded stages:

1. the source-only whole-bearer interpreter; and
2. an optional lexical-evidence augmenter operating on the completed
   CandidateResult.

Both stages use synthetic text or supplied textual descriptions. The broader
architecture may describe spatial, temporal, document and multimodal bearers,
but those capabilities are not implemented here.

## Semantic levels and lenses

`OBJECT → SYMBOL → SIGN → MESSAGE → IMPLICATION` names distinctions, not a
mandatory five-pass pipeline. A rule may produce no node at a level, and a
candidate at one level cannot rewrite its source observation.

| Level | Question |
| --- | --- |
| Object | What item or mark is present? |
| Symbol | What identity or role might the mark have under a convention? |
| Sign | What communicative unit might one or more marks form? |
| Message | What might that unit express? |
| Implication | What consequence is supported by the message and context? |

The recovered design applies four independent lenses at the interpretive
levels:

| Lens | Question |
| --- | --- |
| Atomics | What constituents form this candidate? |
| Dilation | Does considering more already-preserved evidence change the reading? |
| Macro dynamics | What role does the candidate play in the larger structure? |
| Meta context | Which convention or interpretive regime applies? |

Coverage annotations represent fixture coverage; they do not prove that every
lens is completely implemented for every candidate.

## Base interpretation stage

```text
fixture data
    |
    | only fixture_id + bearer
    v
preserve bearer and observations
    |
    v
apply explicit bounded rules
    |
    v
finish and inspect graph
    |
    v
base CandidateResult
```

`engine/minimal_interpreter.py` never consumes fixture answers. `engine/trace.py`
creates whole-segment and line observations, retains source spans and builds
rules, candidates, assessments, alternatives, occurrences, history and
provenance dependencies. `finish()` computes structural errors and the six
compatibility invariants.

The base stage remains usable by itself. Supplying no lexical envelope produces
the same kind of CandidateResult as the previous release, with the explicit
successor version identifier.

## Lexical evidence stage

```text
completed base CandidateResult ----+
                                    +--> verify identity and exact source span
external lexical envelope ---------+    verify provider, records and ranking
                                         verify uncertainty and no-authority
                                                    |
                                                    v
                                      deep-copy and append trace records
                                                    |
                                                    v
                                      augmented CandidateResult
```

The lexical adapter verifies:

- CandidateResult graph integrity and flat projections;
- bearer canonical SHA-256;
- matching fixture and bearer identity;
- target segment, offsets and exact substring;
- containment by the named observation;
- existence of whole-bearer context observation IDs;
- provider version and configuration digests;
- record IDs, provider references, origin classes and source digests;
- exact ranked-record membership;
- ordering-only score semantics;
- status-specific record cardinality and target kind;
- exact unresolved regions;
- the closed authority declaration.

Validation completes before the CLI writes output. Each successful augmentation
returns a deep copy. A later invalid envelope cannot expose a partial file.

## Preservation invariants

For an accepted lexical augmentation:

- the original input objects are not mutated;
- the bearer and bearer hash remain unchanged;
- existing observations, occurrences and history remain unchanged;
- existing claims remain unchanged;
- top-level projections still match their structured collections;
- each new rule references existing source observations;
- lexical records remain source-separated;
- collision and conflict remain distinct;
- `NOT_APPLICABLE` and `UNRESOLVED` remain explicit;
- ranking remains ordering, not meaning selection;
- no evidence grants execution authority.

Stable envelope digests produce stable evidence IDs. Reapplying an identical
envelope is idempotent. Different valid envelopes append in supplied order.

## CandidateResult extension

The top-level CandidateResult contract is unchanged. Integrated lexical records
live at:

```text
interpretation.lexical_evidence[]
```

An entry contains its contract and envelope digest, exact target, provider,
records, ranking, unresolved regions and redundant closed-authority fields.
Related rules and graph nodes are stored in the established interpretation
collections so the existing trace inspector can validate their dependencies.

The input envelope and output item have separate Draft 2020-12 schemas:

```text
schemas/lexical-evidence-envelope.schema.json
schemas/lexical-evidence-result.schema.json
```

`schemas/interpretation.schema.json` references the result schema for the
optional array. CandidateResults without the array remain valid.

## Failure behavior

Contract violations use stable error codes, including:

```text
request_bearer_digest_mismatch
target_span_text_mismatch
record_id_duplicate
ranking_record_set_mismatch
authority_effect_violation
candidate_structural_errors_present
```

The adapter does not repair evidence, infer missing offsets, merge provider
records, choose a winner or downgrade an invalid request into a weaker accepted
state. The command returns exit 2 and emits structured JSON on standard error.

## Validation architecture

The original 94 benchmark fixtures and the eight lexical integration cases have
separate ownership:

```text
fixtures/                 inherited benchmark and locked diagnostic corpus
integration-fixtures/     optional adapter integration contract
```

This prevents a new integration contract from changing the established 82/82
green and 0/12 locked-NFX boundary. Correctness, hardening, loose/fuzzy and
bounded-exhaustion campaigns remain independent evidence. Their success does
not establish semantic truth or real-world robustness.

## Trust boundaries

A valid source reference identifies a claimed source location; it does not
authenticate the provider. A digest establishes representation identity; it
does not establish authorship, chronology, truth, adoption or compatibility.
A provider definition may be incorrect even when its envelope is structurally
valid. SemioTrace records that evidence but does not attest it.

The integration fixtures use invented definitions and provider assertions.
No live corpus is retrieved or bundled.

## Explicit non-capabilities

v0.2.4 does not provide OCR, native document extraction, image or audio
perception, general NLP, live dictionary access, source authentication,
probabilistic sense selection, action dispatch or device control. It also does
not yet transform lexical records into new sign, message or implication claims.
That downstream rule design remains separately gated work.
