# Validation harness correctness pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The pass corrected seven harness contract defects and exposed one previously
hidden engine-output classification defect. The pre-correction 82/82 benchmark
contained a false pass because the grader accepted required values from the
union of claims and provenance.

The corrected harness initially produced 81/82. It identified `SYM-035` as the
sole failure because `scope:bearer_set` was required in provenance but emitted
in claims. Work stopped at that fence. After separate approval, the related-
bearer rule was corrected to emit the scope through provenance, while the
fixture remained unchanged.

The final corrected result is 82/82 with all eighteen regression scripts
passing.

| Stage | Passed | Failed | Qualification |
|---|---:|---:|---|
| Pre-correctness harness | 82 | 0 | Included one channel-collapsing false pass |
| Corrected harness before governed correction | 81 | 1 | `SYM-035` exposed |
| Corrected harness after governed correction | 82 | 0 | No remaining failures |

## Corrected grading contract

### Category fidelity

Values in `expected.provenance` must now be present in candidate `provenance`.
All other current `expected.*` values must be present in candidate `claims`.
A value present only in the wrong channel is reported under
`misclassified_required` and causes a graded failure.

The compatibility field `missing_required` remains, while the report now also
separates `missing_required_claims` and `missing_required_provenance`.

### Evidence modes

Legacy flat CandidateResult JSON remains supported. Its invariant booleans are
labeled `SELF_DECLARED`, its evidence mode is `flat_self_declared`, and verified
source/provenance scores are `null`. Separate declared scores preserve the
reported booleans without representing them as trace verification.

A result containing an interpretation graph is labeled `structured_verified`
only after its graph and preserved bearer pass structural inspection against
the referenced fixture.

### Scoring

Required claim, required provenance and required unknown recall are independent
scores. First-occurrence uniqueness prevents duplicate requirements or
candidate values from inflating denominators. An empty required category has
recall 1.0. Candidate duplicates remain visible in diagnostics.

### Identity and shape

The loaded fixture's internal `fixture_id` must exactly equal the candidate's
requested identifier. A JSON object satisfying both complete fixture and
complete CandidateResult shapes is rejected as ambiguous rather than silently
classified as a fixture.

### Structured levels

Structured candidate, assessment, alternative and provenance records must use
the deterministic prototype level associated with their value prefix. The
focused regression demonstrates rejection of a forged `message:*` record
relabeled as `ANALYSIS`.

### Schema parity

The CandidateResult schema now declares the six required boolean invariants.
The validation-case schema now declares required bearer fields, supported
source shapes, and all seven required `expected.*` arrays. The regression locks
the schema required sets to the executable validator constants. The
interpretation schema was reviewed and did not require a correctness-stage
change.

## False-pass resolution

The `SYM-035` fixture requires:

```text
dilation:D6_RELATED_BEARERS
scope:bearer_set
```

as provenance. The engine formerly emitted the dilation through provenance but
emitted the bearer-set scope through claims. The old claims/provenance union
concealed that discrepancy.

The corrected rule now emits both values through provenance. The fixture was
not modified. `legend_scope_test.py` requires the scope in provenance and
forbids it in claims. `harness_correctness_test.py` also constructs a flat
wrong-channel candidate and confirms that the corrected harness rejects it.

## Validation

- All 18 Python regression scripts passed.
- The corrected benchmark passed all 82 fixtures.
- `SYM-035` was the only outcome changed between the preserved 81/82 failure
  state and the final 82/82 state.
- No previously passing fixture regressed.
- No fixture was added, removed or modified.
- No coverage annotation or threshold was modified.
- `engine/trace.py` was not modified.
- The interpreter change was limited to the approved `SYM-035` output channel.

Preserved hashes:

```text
fixture set
938eb1c435b15640bd452fa4dedcde80d3a4a4bdf98832cc57aef9f8d4bb1874

engine/trace.py
7ce8fa14e74ad86362bdbd2a4cac4391a6faa96f79964747ae3db748a8e62061

coverage/fixture-coverage.json
4e343db6560429d20c36f516c25264283c2659d461b664358243c229af023af3

coverage/taxonomy.json
a37c2dad950c0226ef023c95882ef27a7ab78b5e1c14ea7c97fec6f5127fa7d6

coverage/symbol-families.json
77a2ecdb391334d9a290ff852bd03ef206ebf55b359fbd613d047b561a21fcde
```

## Proof boundary

This pass establishes correctness only for the listed grading contracts and the
supplied synthetic corpus. It is not a security-hardening result, a fuzzing
result, an exhaustive proof, document ingestion, OCR, perception, unrestricted
semantic interpretation or real-world validation.

The hardening, loose-and-fuzzy, exhaustion, new-fixture, packaging and Git
stages remain pending and separately gated.
