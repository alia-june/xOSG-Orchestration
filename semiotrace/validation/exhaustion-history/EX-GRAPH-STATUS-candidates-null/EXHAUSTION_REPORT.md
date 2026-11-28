# Validation harness bounded exhaustion pass

Status: **FAIL — stopped at seventh discrepancy after six corrections**  
Working version: **0.2.3**  
Date: **2026-11-18**

## Current outcome

The declared matrix remains 10,547 cases under the 12,000-case ceiling. Six
separately approved corrections now pass focused tests: candidate invariant
containers, fixture expectation objects, optional title type, structured level
type/enum, 14 interpretation-root required fields, and 74 nested-record required
fields.

After the sixth correction, all 23 regression scripts passed and the benchmark
remained 82/82. The unchanged matrix completed 10,487 expected outcomes and
stopped at case 10,488 when a candidate record with a null `status` was accepted.
No structured status/truth type correction was made.

## Current discrepancy

~~~text
Case ID:             EX-GRAPH-STATUS-candidates-null
Domain:              structured_statuses_and_truth
Expected exit code:  2 (structural error)
Actual exit code:    0 (accepted and graded pass)
Payload SHA-256:     a832021c718e99c2c6183f20013cc0a37e80aac3a7b952e7e093005b27a32393
~~~

The replay payload contains a structured candidate equivalent to:

~~~json
{
  "value": "line:WARNING",
  "level": "ANALYSIS",
  "status": null,
  "truth_assessment": "UNKNOWN"
}
~~~

The full CandidateResult is embedded in the final JSONL row.

## Cause

`interpretation.schema.json` requires both `status` and `truth_assessment` to be
strings for candidates, assessments, alternatives, and provenance records. The
required-presence correction proves the fields exist, but the executable
validator does not generally enforce their JSON type. Special assessment and
alternative rules inspect particular string statuses; ordinary candidate status
does not participate in those rules, so JSON null is accepted.

The preceding empty-string status case passed as expected because the published
schema specifies string type without a minimum length or general enum.

## Completed validation gates

Before this restart:

~~~text
Regression scripts:        23 / 23 PASS
Synthetic benchmark:       82 / 82 PASS
Benchmark failures:         0
~~~

Six prior FAIL states are preserved under `validation/exhaustion-history/`, each
with its original report, matrix, case stream, summary, and hash manifest.

## Current measurements

~~~text
Planned cases:          10,547
Executed cases:         10,488
Expected outcomes:      10,487
Discrepancies:               1
Stopped early:            true
Current status:            FAIL
Unexecuted cases:            59
~~~

No claim is made about the final 59 cells.

## Current artifacts

~~~text
runner/run_validation.py
da7558094349134a05bbb83e33df1d609956a5361991cf1f5454ad0eb7ee92b3

tests/harness_hardening_test.py
ba92377cba5cc173c78bac1cdc45b62c1a6666fce62526983a239a58ec78f9b5

tests/harness_exhaustion_test.py
f887d51a37ba8b877946592f4ca0b8e016ba5f18c1f2a15a54599768e6ce7b56

validation/exhaustion-matrix.json
fde6028b4cb3adc804cc96b4781699e6e578efbbe3fbb1126dba90bd1700c457

validation/exhaustion-cases.jsonl
5b9ec1cbe312a8a68a91fac9fa385167219f49fd1f6df3cb60d3df2b0a5709ef

validation/exhaustion-summary.json
eb27915286f7eaaddb29f98c5ff05575b3d0dba5d7d5be94d4924b17112e73be
~~~

Focused evidence regression:

~~~text
finite exhaustion matrix, six corrections, and status-type stop preservation: PASS
~~~

That PASS verifies the six approved corrections and current evidence. Stage 5
remains incomplete.

## Preservation and proof boundary

No fixture, semantic expectation, coverage annotation, interpreter rule, or
benchmark success row changed. The interpreter hash remains:

~~~text
ae3a0f18ec27b9747ebea8e023c292dedd5dd481ec1d4500c4ed1e983746873b
~~~

This restart proves six bounded corrections and one reproducible structured
status-type gap. It does not establish the final 59 cells, arbitrary graph
states, real-world semantic accuracy, document handling, OCR, perception,
general security, or production readiness.
