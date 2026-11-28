# SemioTrace prototype roadmap

This roadmap records deferred work. An item here is not an instruction to run
it, evidence that it was accepted, or authorization to widen a production
scope. Each production tranche remains separately reviewable.

## Current validated baseline

- [x] Preserve whole synthetic bearers and their declared completeness.
- [x] Emit CandidateResult JSON with claims, unknowns, provenance and
  invariants.
- [x] Preserve structured observations, occurrences, history, alternatives,
  rule records and evidence dependencies where the prototype emits a structured
  interpretation.
- [x] Cover the supplied 82-fixture synthetic suite at 82/82 under the v0.2.3
  pre-correctness harness.
- [x] Cover the benchmark runner itself with deterministic branch tests and a
  full 82-fixture integration test under the corrected harness.
- [x] State that this result does not establish OCR, visual perception,
  unrestricted natural-language interpretation or real-world accuracy.
- [x] Integrate optional post-interpretation lexical evidence without exposing
  fixture answers or selecting a meaning.
- [x] Preserve lexical provider records, collisions, conflicts,
  `NOT_APPLICABLE`, unresolved regions and closed authority fields.
- [x] Keep the eight lexical integration cases separate from the inherited
  94-fixture benchmark corpus.

## Harness assurance sequence

Work these stages in order. Preserve findings from each stage rather than
silently weakening a requirement to recover a green benchmark.

### 1. Correctness pass

- [x] Enforce required-value channel fidelity between claims and provenance.
- [x] Distinguish flat self-declared evidence from verified structured traces.
- [x] Align the executable validators with the published JSON schemas.
- [x] Make grading denominators and empty-category behavior explicit.
- [x] Ensure duplicate values cannot inflate scores.
- [x] Verify referenced fixture identity.
- [x] Preserve deterministic JSON diagnostics and exit-code meanings.
- [x] Add focused correctness regressions and a machine-readable findings
  report.
- [x] Re-run all existing regressions and compare the benchmark fixture by
  fixture.

### 2. Benchmark test-coverage pass

- [x] Make benchmark imports side-effect free.
- [x] Separate per-fixture execution, aggregation, Markdown rendering, report
  writing and CLI exit policy into testable functions.
- [x] Test pass, semantic failure, engine timeout/error/exception, missing
  candidate output, validator timeout/error/exception, invalid/empty report,
  invalid report shape and fixture-identity mismatch branches.
- [x] Test stable ordering, empty and mixed aggregates, percentage arithmetic,
  JSON/Markdown agreement and temporary output destinations.
- [x] Preserve default evidence-collection exit behavior and add opt-in
  --require-all-pass regression-gate behavior.
- [x] Run the real 82-fixture corpus as a normal regression without modifying
  production reports.
- [x] Require one distinct structured-verified result row per fixture.
- [x] Add machine-readable and human-readable benchmark coverage reports.

### 3. Hardening pass

- [x] Reject path traversal and require resolved fixture paths to remain inside
  the fixture directory.
- [x] Bound input bytes, JSON nesting, list sizes, string sizes and diagnostic
  output.
- [x] Exercise malformed UTF-8, malformed JSON, non-object roots and hostile
  scalar/container substitutions.
- [x] Exercise duplicate JSON keys and define their rejection policy.
- [x] Exercise unknown, missing, contradictory and over-specified fields.
- [x] Exercise forged hashes, spans, node IDs, family links, rule IDs,
  dependency IDs and cycles.
- [x] Exercise timeouts and controlled resource exhaustion.
- [x] Confirm malformed inputs produce controlled JSON errors without partial
  result files or tracebacks.
- [x] Add a hardening report with replayable cases and exact limits.

### 4. Loose-and-fuzzy pass

- [x] Define benign representation variations separately from semantic
  mutations.
- [x] Test JSON key order, harmless formatting, line endings and supported
  Unicode representations without relaxing semantic requirements.
- [x] Add deterministic seeded mutations for near-valid fixtures, candidates
  and interpretation graphs.
- [x] Measure false acceptance and false rejection for each mutation family.
- [x] Minimize failing mutations into replayable cases.
- [x] Do not substitute approximate string matching for exact fixture
  requirements.
- [x] Record the seed, mutation operator and original input hash for every
  retained failure.

### 5. Exhaustion pass

Status: **PASS.** The declared 10,547-case matrix completed twice with 10,547
expected outcomes, zero discrepancies, and byte-identical artifacts. Seven
pre-correction states remain preserved in `validation/exhaustion-history/`.

- [x] Declare a finite state matrix before calling the pass exhaustive.
- [x] Enumerate required/optional field presence and supported field types.
- [x] Enumerate requirement-channel placement, duplicates and list ordering.
- [x] Enumerate invariant true/false/missing/non-boolean combinations.
- [x] Enumerate uncertainty states and alternative-retention conditions.
- [x] Enumerate structured-node levels, statuses, truth assessments, source
  segments, spans and dependency mutations within declared bounds.
- [x] Enumerate CLI pass, graded-fail and structural-error outcomes.
- [x] Report exercised combinations, pruned combinations and explicit
  out-of-scope states.

### 6. New fixture cycle

- [x] Design new semantic fixtures only after the five harness-assurance
  passes.
- [x] Keep the existing 82 fixtures immutable as the original corpus.
- [x] Review new fixtures for independence rather than paraphrase count.
- [x] Add adversarial pairs, metamorphic families, forbidden inferences and
  required uncertainty states.
- [x] Establish thresholds before running the interpreter against the new set.
- [x] Preserve failures as evidence; do not rewrite expected results to match
  engine output.
- [x] Re-run coverage and benchmark reports after fixture review.

Status: **LOCKED DIAGNOSTIC BASELINE PRESERVED.** The immutable original corpus
remains 82/82. The NFX baseline remains 0/12, with all failures preserved. The
expanded benchmark, coverage, correctness, hardening, loose/fuzzy and bounded
exhaustion contracts explicitly distinguish original-corpus ownership from the
94-fixture diagnostic view. v0.2.4 does not attempt to repair NFX cases.

## Lexical-evidence integration

- [x] Keep base bearer interpretation complete before lexical augmentation.
- [x] Validate fixture identity, bearer digest, exact target span and named
  observation containment.
- [x] Preserve whole-bearer context IDs and source-separated provider records.
- [x] Treat ranking scores as ordering only, never probabilities or meaning
  selection.
- [x] Distinguish collision, conflict, not-applicable and unresolved states.
- [x] Reject forged authority and source-span mismatch atomically.
- [x] Support idempotent repeat evidence and ordered distinct envelopes.
- [x] Extend the interpretation schema without changing CandidateResult's
  top-level contract.
- [x] Add six accepted and two rejected synthetic integration cases.
- [x] Retain the inherited 94 fixture files byte-for-byte.

Deferred lexical work remains separately gated:

- [ ] Define reviewed rules for using lexical records as evidence for symbol,
  sign, message or implication candidates without automatic sense selection.
- [ ] Define an offline provider adapter for a reviewed lexical corpus.
- [ ] Add provider authenticity and version-governance policy; digests alone do
  not establish either.
- [ ] Add bearer-local lexical scope beyond the current exact target and
  whole-bearer context references.

## Deferred document-observation program

Document support begins with source observation and provenance. It must not be
described as document understanding merely because text extraction succeeded.

### Common document contract

- [ ] Define immutable document-byte hashes and extraction-run metadata.
- [ ] Define document, part, page, region, block, line, run, table and cell
  locators without flattening them into an untraceable string.
- [ ] Distinguish source bytes, native text, OCR output and interpretation.
- [ ] Preserve extraction alternatives, reading-order alternatives,
  unsupported content and completeness states.
- [ ] Define backward-compatible CandidateResult source locators.
- [ ] Add adapter fixtures before adding document-derived semantic fixtures.

### Plain text

- [ ] Add a UTF-8 text adapter with byte and code-point provenance.
- [ ] Test LF, CRLF, significant whitespace, tabs, form feeds, Unicode
  normalization declarations, malformed encoding and clipped extracts.

### DOCX

- [ ] Add a born-digital DOCX observation adapter without executing macros or
  following external relationships.
- [ ] Preserve package part, paragraph, run, style, list, table and cell
  identity.
- [ ] Cover headings, sections, headers, footers, footnotes, endnotes,
  hyperlinks, comments, tracked changes, hidden/deleted text, text boxes,
  drawings and embedded images.
- [ ] Test visible tokens split across multiple runs.
- [ ] Report unsupported or ambiguous constructs instead of silently dropping
  them.

### PDF

- [ ] Add a native-text PDF observation adapter with document hash, page,
  block, line and bounding-box provenance.
- [ ] Preserve extraction-order and reading-order alternatives.
- [ ] Cover columns, repeated headers/footers, rotation, overlap, ligatures,
  vector symbols, tables, cropping and mixed native/image pages.
- [ ] Distinguish reported font size and visual salience from operational
  importance.

### Scans and OCR

- [ ] Preserve the source page image as the immutable observation basis.
- [ ] Record OCR engine identity, configuration, confidence and image
  coordinates.
- [ ] Preserve uncertain characters and competing OCR candidates.
- [ ] Cover skew, rotation, blur, partial capture, missing glyphs, punctuation
  confusion, symbol/text confusion and column merging.
- [ ] Prevent low-confidence OCR from becoming unquestioned source truth.

### Document robustness and safety

- [ ] Bound file size, decompression, page count, relationship count, XML depth,
  image size, extraction time and generated observations.
- [ ] Cover malformed ZIP/DOCX packages, missing parts, malformed XML,
  encrypted PDFs, malformed PDFs and oversized embedded objects.
- [ ] Never execute macros, scripts or embedded objects.
- [ ] Never follow external document relationships without a separate explicit
  authority boundary.
- [ ] Keep real-document corpus work separate from synthetic adapter-contract
  validation.

## Release and repository work

- [x] Reconcile successor version strings and release notes after the assurance
  sequence.
- [x] Generate final integration reports and a content manifest.
- [x] Build the approved isolated versioned ZIP artifact.
- [x] Verify archive contents, paths, manifest hashes and extracted tests after
  packaging.
- [ ] Treat commit, push, pull request, merge, release and publication as
  separate repository gates.
