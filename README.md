# System Research Integration and Evidence Orchestration

# xOSG Orchestration

**Public discovery:** [Research directory](https://alia-june.github.io/research.html#orchestration) · [Machine index](https://alia-june.github.io/machine.html) · [Component map](https://alia-june.github.io/repositories/xosg-orchestration/index.json). Reference-only navigation; no execution or production authority.

[![Status: Research integration](https://img.shields.io/badge/status-research%20integration-2563eb)](PUBLICATION_EVENTS.md)
[![Instrumentation: Not established](https://img.shields.io/badge/instrumentation-not%20established-475569)](ONE-SHOT.md)
[![Alpha-Lock: Not cleared](https://img.shields.io/badge/Alpha--Lock-not%20cleared-b45309)](production%20gate/LOCK_AND_DECISIONS.md)

**The contract says what must hold. Orchestration organizes the work and evidence needed to test those claims. Instrumentation would show what a running implementation actually did.** This repository covers the middle step: approval-gated research integration. It does not wire the prototypes together or establish a single operating system.

> [!IMPORTANT]
> **Research publication only.** Operational instrumentation is not established, Production Gate remains locked, and Alpha-Lock has not cleared. Admitting a component to this repository is not permission to deploy or run an external effect.

## Pick a reading route

| If your question is… | Start with | What you can learn |
| --- | --- | --- |
| What did this project set out to do? | [One-shot reading edition](ONE-SHOT.md) | How the contract, proposed controls, and separate interpretation prototype fit into the research. |
| What would have to be proved? | [Production Gate](production%20gate/README.md) → [Proofs and UNKNOWNs](production%20gate/PROOFS_AND_UNKNOWNS.md) | The proposed controls, open obligations, and limits of the records. |
| What does a bounded interpretation look like? | [SemioTrace walkthrough](semiotrace/HOW_TO.md) | How synthetic examples separate observed evidence from candidate readings. |
| What was approved for publication? | [Publication events](PUBLICATION_EVENTS.md) → [PG-RDG-01 publication review](production%20gate/PUBLICATION_REVIEW.md) | What was admitted, what was checked, and what was not authorized. |
| How do I retrieve the gate build inputs? | [Gate retrieval kit](build-inputs/README.md) | Download the pinned research sources and verify their integrity; no operational release. |

## 1. Place orchestration in the larger system

```mermaid
flowchart TD
  accTitle: From contract through research to possible instrumentation
  accDescr: The xOSG-1 contract frames two separate research tracks. Their findings may inform a future realization, but there is no runtime connection or gate clearance.
  C["xOSG-1 Operations Contract<br/>Rules, authority and constraints"]
  O["xOSG Orchestration<br/>Organize scoped research and evidence"]
  G["Production Gate<br/>Controls, recovery, open proofs"]
  S["SemioTrace<br/>Bounded synthetic interpretation"]
  I["Future es-xOSG-9<br/>Instrumentation not established"]
  V["Compare observed behavior<br/>against the contract"]
  C -->|"sets the questions"| O
  O -->|"reviews controls"| G
  O -->|"reviews interpretation evidence"| S
  G -.->|"bounded findings may inform"| I
  S -.->|"bounded findings may inform"| I
  I -.->|"would need observable evidence"| V
  C -.->|"defines the comparison"| V
```

The two tracks are independent; neither supplies runtime input or authority to the other. Within the proposed Orchestrator design, declared rules, evidence, deterministic methods, bounded heuristics, and permitted tools precede generative synthesis. Synthesis is a last resort for producing a candidate, not a source of authority. The name `es-xOSG-9` is reserved for an instrumented realization **if established**. The dotted lines do not show a delivery schedule, integration, or gate clearance.

## 2. Review a claim before carrying it forward

```mermaid
flowchart TD
  accTitle: How a claim moves through evidence review
  accDescr: A missing or conflicting record keeps the claim open. Supported evidence produces only a scoped finding. A new material record can reopen review.
  A["Name the claim, revision and boundary"]
  E{"Does the cited evidence<br/>support that exact claim?"}
  H["Keep the gap open<br/>Record what is missing or conflicting"]
  B["Keep only the supported finding<br/>Record scope and exclusions"]
  R["New evidence or material change"]
  A --> E
  E -->|"no or unknown"| H
  E -->|"within the examined scope"| B
  H -.-> R
  B -.->|"revise if a premise changes"| R
  R -->|"reassess affected claims"| A
```

**Worked example:** the [SemioTrace walkthrough](semiotrace/HOW_TO.md) contrasts WB-021, which includes a separate observed `ALARM ACTIVE` line, with WB-031, which contains those words only inside a conditional. The pair helps test whether supplied text supports a distinction the prototype is meant to preserve. It does not show that a real alarm activated, that an instruction had authority, or that an operational control fired. Use the [proof register](production%20gate/PROOFS_AND_UNKNOWNS.md) the same way: carry forward a bounded result and keep unsupported obligations open.

## 3. Keep publication, assurance, and permission separate

```mermaid
flowchart TD
  accTitle: Publication does not grant operational release
  accDescr: An approved pull request can establish repository placement. Integrity checks, independent assurance, and runtime authorization require separate evidence.
  P["Component branch and reviewed PR"]
  M["Repository placement"]
  H["Integrity evidence<br/>Which bytes were published?"]
  T["Independent assurance<br/>Which claims were independently checked?"]
  A["Runtime authorization<br/>Which exact effect is permitted?"]
  P --> M
  M -.->|"separate question"| H
  M -.->|"separate question"| T
  M -.->|"not granted by publication"| A
```

A component admission records its source boundary and revision, validation evidence, provenance, uncertainties, and limitations. Keep publication approval separate from byte identity, independent review, and operational clearance. The [publication ledger](PUBLICATION_EVENTS.md) is the place to verify those distinctions, including which reviews were not recorded.

## Research components

### [Production Gate | PG-RDG-01](production%20gate/README.md)

A preserved research snapshot of the xOSG-1 Operations Contract, proposed interlocking controls, recovery experiments, and recursive development. It includes the governing synthesis, lock and decision ledger, proof and UNKNOWN register, reproducibility index, and 14 preserved research archives. The publication record reports 11 proof obligations and 14 UNKNOWNs still open. Earlier publication-held or no-write statuses inside the immutable snapshot describe its preparation; the later [publication event](PUBLICATION_EVENTS.md) records admission without altering those records. No new license was assigned by that intake.

### [SemioTrace v0.2.4](semiotrace/README.md)

An implementation-neutral research prototype for producing provenance-bearing interpretations of supplied synthetic text. It retains whole-bearer context, competing readings, uncertainty, and evidence dependencies. The optional lexical-evidence stage is separate and does not select a meaning or grant execution authority. The included harness exercises declared synthetic fixtures, uncertainty cases, fuzzy mutations, and bounded exhaustion. Those results do not establish OCR, perception, general document understanding, or real-world semantic correctness.
