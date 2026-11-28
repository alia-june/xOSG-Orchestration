# xOSG Orchestration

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
