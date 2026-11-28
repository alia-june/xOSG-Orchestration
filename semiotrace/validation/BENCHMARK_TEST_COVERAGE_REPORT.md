# Benchmark test-coverage pass

Status: **PASS**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Outcome

The benchmark runner is now independently covered by deterministic branch tests
and a full 82-fixture integration test. The benchmark is part of the ordinary
regression suite rather than only a separate post-test command.

| Result | Before | After |
|---|---:|---:|
| Total regression scripts | 18 | 20 |
| Benchmark-specific scripts | 0 | 2 |
| Synthetic fixtures | 82 | 82 |
| Passing fixtures | 82 | 82 |
| Failing fixtures | 0 | 0 |
| Distinct fixture rows | not asserted | 82 |
| Misclassified result rows | not asserted | 0 |
| Unverified result rows | not asserted | 0 |

## Testable benchmark structure

Importing engine.benchmark no longer executes the benchmark or writes reports.
The implementation now separates:

- fixture identity recovery;
- one-fixture interpreter and validator execution;
- ordered corpus aggregation;
- Markdown rendering;
- JSON and Markdown report writing;
- summary generation;
- report-to-exit-code policy;
- CLI orchestration.

Tests can inject deterministic subprocess outcomes and temporary report
destinations without modifying the interpreter, validator, fixtures or
production reports.

## Covered execution branches

benchmark_contract_test.py covers:

- a passing validator result;
- a graded semantic failure;
- engine timeout;
- engine launch exception;
- engine nonzero process exit;
- engine success without candidate output;
- validator timeout;
- validator launch exception;
- validator invalid JSON;
- validator empty output;
- validator non-object JSON;
- validator structural error;
- validator fixture-identity mismatch;
- empty fixture collections;
- deterministic fixture ordering;
- aggregate count and percentage arithmetic;
- JSON and Markdown agreement;
- import and reload without report writes;
- default completed-run exit zero;
- opt-in all-pass failure exit one;
- opt-in all-pass success exit zero.

These are deterministic synthetic process cases, not new semantic fixtures.

## Full-corpus integration

benchmark_corpus_test.py runs the real interpreter and corrected validator over
all 82 fixtures. It directs reports to a temporary directory and verifies that
the production reports remain byte-unchanged during the test.

For every row, it requires:

~~~text
document_type
fixture_id
fixture_file
pass
missing_required
missing_required_claims
missing_required_provenance
misclassified_required
forbidden_present
missing_required_unknowns
invariant_failures
duplicate_input_values
verification
scores
validator_exit_code
~~~

All 82 rows are passing, distinct by fixture file and fixture ID, free of
missing or misclassified requirements, and labeled structured_verified with
structural verification PASS.

This directly covers the corrected channel-fidelity contract that exposed the
earlier SYM-035 false pass.

## CLI policy

The default evidence-collection command remains:

~~~powershell
python engine/benchmark.py
~~~

A completed default run returns zero even when fixture failures are retained in
the report.

The regression-gate command is:

~~~powershell
python engine/benchmark.py --require-all-pass
~~~

Its exit contract is:

| Condition | Exit |
|---|---:|
| Completed and all fixtures pass | 0 |
| Completed and one or more fixtures fail | 1 |
| Benchmark cannot complete correctly | 2 |

The production all-pass command returned zero and regenerated reports containing
82 distinct fixture IDs, 82 distinct fixture files, zero misclassified rows and
zero unverified rows.

## Report contract

The JSON report is the authoritative structured report. Markdown is rendered
from the same in-memory report and is tested for agreement on:

- engine label;
- fixture count;
- passed count;
- failed count;
- percentage;
- failure list;
- synthetic-only proof boundary.

Failure rows now distinguish failure_stage and failure_kind rather than
overloading one undifferentiated error string.

## Preservation

The following remained byte-identical to the completed correctness state:

~~~text
engine/minimal_interpreter.py
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b

engine/trace.py
7ce8fa14e74ad86362bdbd2a4cac4391a6faa96f79964747ae3db748a8e62061

runner/run_validation.py
18fe524615d5899869a2079bb3dfcf354bc682864daeb87f26ce7f972bf7d823

82-fixture set
938eb1c435b15640bd452fa4dedcde80d3a4a4bdf98832cc57aef9f8d4bb1874

coverage/fixture-coverage.json
4e343db6560429d20c36f516c25264283c2659d461b664358243c229af023af3

coverage/taxonomy.json
a37c2dad950c0226ef023c95882ef27a7ab78b5e1c14ea7c97fec6f5127fa7d6

coverage/symbol-families.json
77a2ecdb391334d9a290ff852bd03ef206ebf55b359fbd613d047b561a21fcde
~~~

No fixture, semantic rule, trace rule, validator rule, schema or coverage
annotation changed.

## Proof boundary

This pass establishes regression coverage for the benchmark branches and the
current 82-fixture integration contract. It is not security hardening, fuzzing,
exhaustive state enumeration, new semantic fixture coverage, document
ingestion, OCR, perception or real-world validation.

The hardening, loose-and-fuzzy, exhaustion and new-fixture stages remain pending
and separately gated.
