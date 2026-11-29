# xOSG Orchestration

[![Status: Research integration](https://img.shields.io/badge/status-research%20integration-2563eb)](PUBLICATION_EVENTS.md)
[![Instrumentation: Not established](https://img.shields.io/badge/instrumentation-not%20established-475569)](ONE-SHOT.md)
[![Alpha-Lock: Not cleared](https://img.shields.io/badge/Alpha--Lock-not%20cleared-b45309)](production%20gate/LOCK_AND_DECISIONS.md)

**Orchestration is the step between specifying the rules and building a system that can enforce and demonstrate them.** This repository is the research integration surface for that step. It brings proposed controls and bounded prototypes into review while leaving their evidence and authority separate. The instrumented realization would be named `es-xOSG-9` only once it exists. Instrumentation is not established, and Alpha-Lock is not cleared.

## Where this fits in xOSG

```mermaid
flowchart TD
  C["xOSG-1 Operations Contract: rules and authority"]
  O["Orchestration research: coordinate bounded components"]
  G["Production Gate: constraints and recovery research"]
  S["SemioTrace: separate interpretation experiment"]
  E{"What does the evidence support?"}
  H["Record the gap; revisit only with new evidence"]
  I["Future instrumentation: es-xOSG-9"]
  V["Test observed behavior against the contract"]
  C -->|"sets the boundary"| O
  O -->|"reviews proposed controls"| G
  O -->|"reviews candidate evidence"| S
  G --> E
  S --> E
  E -->|"missing or inconclusive"| H
  H -.->|"new evidence can reopen review"| O
  E -.->|"bounded finding may inform"| I
  I --> V
  C -.->|"defines what to verify"| V
```

The two research branches are independently reviewed; the shared question is a review lens, not a data connection between them. **Production Gate** asks whether proposed controls, recovery and containment have adequate support. **SemioTrace** asks what a synthetic bearer supports without selecting a lexical meaning or granting execution authority. The Orchestrator gives declared rules, evidence, bounded methods and permitted tools priority; generative synthesis is a last resort and yields a candidate for review.

The dotted routes show contingent relationships. A bounded finding can inform later implementation, while a gap stays open unless new evidence warrants another pass. The diagram does not depict gate clearance. Actual instrumentation would need observable behavior checked against the contract; even a successful check would not clear Alpha-Lock or authorize production. Neither instrumentation nor its operational verification is established.

Here, **Production Gate** supplies proposed controls, recovery research and open proof obligations. **SemioTrace** is an independent synthetic-text prototype that preserves competing readings and their evidence. Its lexical-evidence stage does not pick a meaning or grant execution authority. It is not wired into the gate.

## Start here

| If you want to… | Read |
| --- | --- |
| Read the repository in one sitting | [One-shot reading edition](ONE-SHOT.md) |
| Inspect the proposed gates, recovery research and open proofs | [Production Gate](production%20gate/README.md) |
| Run a local synthetic-text example | [SemioTrace walkthrough](semiotrace/HOW_TO.md) |
| Check what publication actually established | [Publication events](PUBLICATION_EVENTS.md) |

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
