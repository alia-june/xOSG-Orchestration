# How to run and inspect SemioTrace v0.2.4

Use Python 3.10 or newer from the release root. Runtime interpretation uses the
standard library only. The schema tests additionally require
`jsonschema==4.26.0`; the validation environment is not distributed.

## Base interpretation

Generate and grade the synthetic conditional cases:

```powershell
python -B engine\minimal_interpreter.py fixtures\wb-021.json -o wb-021.candidate.json
python -B runner\run_validation.py wb-021.candidate.json

python -B engine\minimal_interpreter.py fixtures\wb-031.json -o wb-031.candidate.json
python -B runner\run_validation.py wb-031.candidate.json
```

`WB-021` includes a separate observed `ALARM ACTIVE` line, while `WB-031`
contains the words only inside a conditional directive. The latter does not
activate its own condition. This example interprets supplied synthetic text; it
is not emergency guidance.

Inspect the preserved structures:

```powershell
$candidate = Get-Content .\wb-021.candidate.json -Raw | ConvertFrom-Json
$candidate.interpretation.bearer
$candidate.interpretation.observations
$candidate.interpretation.candidates
$candidate.interpretation.assessments
```

## Lexical integration

Run the collision example:

```powershell
python -B engine\minimal_interpreter.py `
  integration-fixtures\lexint-002-collision\fixture.json `
  --lexical-evidence integration-fixtures\lexint-002-collision\envelope.json `
  -o lexical-collision.candidate.json
```

Inspect the result:

```powershell
$result = Get-Content .\lexical-collision.candidate.json -Raw | ConvertFrom-Json
$result.interpretation.lexical_evidence
$result.interpretation.alternatives
$result.interpretation.assessments
$result.provenance
$result.claims
```

Expected properties include:

```text
lexical_evidence[0].status     COLLISION
meaning_selected              False
execution_allowed             False
authority_effect              NONE
lexical alternatives          2 AMBIGUOUS records
lexical definitions in claims 0
```

The base interpreter may still report `interpretation:UNRESOLVED` for a bearer
outside its rule set. Lexical evidence availability does not imply that every
sign, message or implication has been resolved.

## Multiple envelopes

`--lexical-evidence` may be repeated:

```powershell
python -B engine\minimal_interpreter.py fixture.json `
  --lexical-evidence first-envelope.json `
  --lexical-evidence second-envelope.json `
  -o combined.candidate.json
```

All envelopes must name the same fixture and preserved bearer. Distinct valid
envelopes append in command order. The same envelope applied twice produces one
entry.

## Atomic rejection

The forged-authority case must fail:

```powershell
python -B engine\minimal_interpreter.py `
  integration-fixtures\lexint-007-forged-authority\fixture.json `
  --lexical-evidence integration-fixtures\lexint-007-forged-authority\envelope.json `
  -o should-not-be-written.json
```

Expected exit code: 2. Expected error code:

```text
authority_effect_violation
```

The source-span mismatch case likewise returns:

```text
target_span_text_mismatch
```

If the output file already exists, either rejection leaves it unchanged. If a
later envelope in a multi-envelope command fails, no partially augmented file
is emitted.

## Run validation

Run all individual test scripts:

```powershell
Get-ChildItem .\tests\*.py | Sort-Object Name | ForEach-Object {
    python -B $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Test failed: $($_.Name)" }
}
```

Run the 19 adapter unit tests directly:

```powershell
python -B -m unittest tests.lexical_adapter_unit_test -v
```

Run the benchmark without rewriting release reports by importing its builder,
or run the CLI to intentionally refresh the reports:

```powershell
python -B engine\benchmark.py
```

The expected benchmark boundary is:

```text
82 original SYM/WB fixtures pass
12 locked NFX fixtures fail
94 total fixtures
```

Those 12 failures are preserved diagnostic evidence.

## Validate schemas

```powershell
python -B tests\lexical_schema_test.py
```

Schema validity is necessary but not sufficient. Exact target text, bearer
digest equality, observation containment and unresolved-region equality are
cross-document checks performed by the adapter.

## Read diagnostics cautiously

Exit 0 means the requested local check passed. Exit 1 from fixture grading means
semantic expectations were not met. Exit 2 means malformed or rejected input.
None of those statuses proves real-world meaning, safety or authority.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the evidence model and
`validation/lexical-integration-report.md` for packaged validation results.
