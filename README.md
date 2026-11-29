# xOSG Orchestration

> **Two research tracks: governing effects and interpreting evidence.**  
> Production Gate records the proposed controls for admitting a bounded effect. SemioTrace runs a synthetic-text interpreter that preserves competing readings and their evidence. The projects are not wired together. Alpha-Lock is not cleared.

| Start here if you want to… | Read |
| --- | --- |
| Read the whole repository in one sitting | [One-shot reading edition](ONE-SHOT.md) |
| Inspect the proposed gates, recovery research and open proofs | [Production Gate](production%20gate/README.md) |
| Run a local synthetic-text example | [SemioTrace walkthrough](semiotrace/HOW_TO.md) |
| Check what publication actually established | [Publication events](PUBLICATION_EVENTS.md) |

```mermaid
flowchart TD
  R[xOSG-Orchestration research]
  R --> G[Production Gate: proposed controls and recovery research]
  R --> S[SemioTrace: bounded interpretation and evidence]
```

*Reading map: the branches are independent components, not a runtime pipeline.*

This repository is an approval-gated integration surface for independently
bounded xOSG research prototypes.

Each admitted component retains its own scope, architecture, validation,
provenance, uncertainty, and limitation statements. Placement here does not
turn separate prototypes into a single operating system, establish production
readiness, or authorize deployment.

## Admission workflow

Components enter through a dedicated branch and reviewed pull request. An
admission should identify its source boundary, preserve relevant provenance,
state its validation evidence, and avoid claims beyond what that evidence
supports.

## Components

- **[Production Gate - PG-RDG-01](production%20gate/README.md)** - Research snapshot of the xOSG-1 Operations Contract, interlocking controls, recovery experiments and conceptual recursive development. Includes the governing synthesis, decision/lock ledger, proof and UNKNOWN register, reproducibility index and 14 preserved research archives.

This is research publication, not deployment or operational instrumentation. The documented production gate remains locked, Alpha-Lock remains uncleared, and all eleven proof obligations and fourteen UNKNOWNs remain open. Earlier candidate statements such as publication held or no repository write are retained inside the immutable snapshot as historical preparation status; this directory entry records its publication.

Start with the [proofs and unknowns](production%20gate/PROOFS_AND_UNKNOWNS.md) and [publication review](production%20gate/PUBLICATION_REVIEW.md) before relying on the historical results. No new license is assigned by this intake. [Publication event and approval boundaries](PUBLICATION_EVENTS.md).

### [SemioTrace](semiotrace/)

SemioTrace v0.2.4 is an implementation-neutral research prototype for
constructing provenance-bearing candidate interpretations from synthetic text
bearers. It preserves whole-bearer context, alternatives, uncertainty, and
evidence dependencies across candidate symbols, signs, messages, and
implications. An optional lexical-evidence stage is kept separate from the base
interpretation result.

Its included harness exercises a synthetic fixture corpus, adversarial
uncertainty states, loose/fuzzy mutations, and bounded exhaustion cases. Those
tests establish behavior only within their declared fixtures and invariants;
they do not establish OCR, visual perception, general document understanding,
or real-world semantic correctness.
