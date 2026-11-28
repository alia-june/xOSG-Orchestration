# Validation harness hardening pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The corrected harness now has explicit path, parser, resource, graph and
diagnostic boundaries. All 21 regression scripts pass and the hardened
production benchmark remains 82/82.

No semantic fixture, fixture expectation, interpreter rule or coverage
annotation changed.

## Declared synthetic-harness limits

| Resource | Limit |
|---|---:|
| Input JSON file | 8,388,608 bytes |
| JSON nesting depth | 64 |
| Parsed JSON nodes | 100,000 |
| Items in one list | 10,000 |
| Characters in one string | 1,048,576 |
| Fixture identifier | 128 characters |
| Retained diagnostic | 4,096 characters |
| Interpreter or validator subprocess | 10 seconds |

These limits apply to the synthetic validation harness. They are not document,
PDF, DOCX, image or OCR limits.

## Path and identity containment

Fixture IDs must match:

~~~text
^[A-Z][A-Z0-9_-]{0,127}$
~~~

The resolved fixture path must be a direct child of the fixture directory, and
the loaded fixture's internal ID must exactly match the requested ID.

Traversal strings, Windows-style paths, URL-like values, dotted filenames,
lowercase IDs and overlong IDs are rejected structurally before fixture loading.

## Strict JSON behavior

The loader now rejects:

- duplicate object keys;
- NaN;
- Infinity;
- negative Infinity;
- invalid UTF-8;
- unsupported top-level types;
- malformed JSON;
- parser recursion failure;
- inputs exceeding any declared resource limit.

Limits are enforced by iterative traversal after parsing. Object keys and values
both contribute to the node limit.

## Extension-field policy

Unknown top-level CandidateResult metadata remains allowed for
implementation-neutral extension. Unknown invariant names are retained but are
nonauthoritative. Neither can satisfy required fields or alter grading.

Unknown expected fixture categories remain rejected. Inputs satisfying both
complete fixture and complete candidate shapes remain ambiguous and invalid.

## Structured graph hardening

The trace inspector rejects forged:

- bearer hashes and preserved sources;
- observation and occurrence spans;
- occurrence text, identity and family links;
- rule IDs and evidence dependencies;
- self-dependencies and multi-node cycles;
- graph completeness;
- candidate scope;
- implication dependencies;
- history states, self-supersession and missing lineage dependencies;
- effective-history cardinality;
- conflict alternative retention;
- NOT_APPLICABLE truth assessments;
- flat versus structured projections.

Evidence-cycle detection is iterative. A valid 1,500-node dependency chain
passes without relying on Python recursion depth; adding a back-edge is rejected.

## Diagnostic containment

Validator diagnostic structures have bounded string length, collection length
and diagnostic nesting. The benchmark retains at most 4,096 characters from
engine or validator process diagnostics and marks truncation.

The replay suite verifies both oversized engine and oversized validator
diagnostics.

It also directs benchmark output to a deliberately invalid destination. The
benchmark returns controlled JSON exit code 2 without a traceback or partial
report directory.

## Malformed-type matrix

The hardening test substitutes incompatible scalar and container values into:

- fixture ID;
- bearer and bearer fields;
- expected and each expected category;
- forbidden inference, required unknown, property and note arrays;
- claim, unknown and provenance arrays;
- invariants and each required invariant;
- interpretation structures through targeted graph mutations.

This is a bounded matrix. The later exhaustion stage will define and enumerate a
larger finite state space.

## Validation

~~~text
Regression scripts:        21 / 21 PASS
Synthetic benchmark:       82 / 82 PASS
Distinct fixture IDs:      82
Distinct fixture files:    82
Misclassified rows:         0
Unverified rows:            0
Previously passing losses:  0
~~~

The production benchmark JSON and Markdown hashes remain unchanged because all
normal success rows retain the same contract:

~~~text
engine/benchmark-report.json
d732fe0c18a73b1f28b35fbd4f91e1c18564785422b2bfa0598395580168c527

engine/benchmark-report.md
8eb861ef923d3aa41bf0ff3225e6a97c0f4f8cad776a57ccafcb936e1af6c17c
~~~

## Preservation

~~~text
engine/minimal_interpreter.py
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b

82-fixture set
938eb1c435b15640bd452fa4dedcde80d3a4a4bdf98832cc57aef9f8d4bb1874

coverage/fixture-coverage.json
4e343db6560429d20c36f516c25264283c2659d461b664358243c229af023af3

coverage/taxonomy.json
a37c2dad950c0226ef023c95882ef27a7ab78b5e1c14ea7c97fec6f5127fa7d6

coverage/symbol-families.json
77a2ecdb391334d9a290ff852bd03ef206ebf55b359fbd613d047b561a21fcde
~~~

## Proof boundary

This pass validates the declared limits and replay cases. It does not establish
security against every possible hostile input, operating-system sandboxing,
randomized fuzzing, exhaustive state coverage, document parser safety, OCR,
perception or real-world semantic accuracy.

Loose-and-fuzzy testing, bounded exhaustion and new semantic fixtures remain
pending and separately gated.
