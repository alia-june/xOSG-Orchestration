# R6 — tentative mutation and synchronized lock-in

Disposition: PASS_WITHIN_TESTED_LINUX_SCOPE; production not cleared. No publication.

## Invariants and implementation

The runtime MutationJournal serializes navigation promotion independently of the navigator's existing reentrant state lock. GENESIS and COMMIT records establish authority. INTENT, VALIDATED, and SYNC records are not authoritative. A canonical JSON candidate includes the target path, resource identity, observed stamp, intent generation and immutable listings. The witness record hashes the exact candidate, binds the predecessor and synchronization acknowledgment, and the controller revalidates descriptor/path binding and generation immediately before atomic SQLite COMMIT. The application then projects the committed state to its UI. Rejection appends ABORT unless the journal is blocked or discard fails; the previous state remains authoritative. Postcommit interruption must reconcile the successor, not abort it. On restart, the journal is replayed and intact incomplete transactions are explicitly abandoned. Corrupt or ambiguous current transaction evidence blocks further promotion. Persistent mode is optional; default state/history is process-local.

## Executed verification

R5 manifest 36/36 verified. Separate self-tests: 9 supervisor, 7 checkpoint gate, 7 independent witness auditor; all passed. Final mandatory inventory: 83 (64 inherited, 19 new). Two supervised runs 83/83 each, seeds 2200–2219 and 2220–2239; durations 19.577 and 20.006 seconds. 200,000 randomized operations + 40,000 independent action-model operations; 158,000 exhaustive viewport checks plus the inherited fanout viewport tests; 60 deterministic R5 race matrix injections; 14 abrupt process exits across the new transaction tests. Six additional separately captured crash cases all passed and retain raw witness rows. No missing or skipped mandatory tests, failed assertions, residual observed descendants, or staging/home/tmp residue in final supervised passes. Input source hashes identical across both passes. Counts refer to completed tests, not unique defects or proof.

## Requested fault inventory

1. Before intent: predecessor preserved, no transaction created.
2. During construction: interruption at construction entry; predecessor preserved, abort recorded. Inherited target-scan checkpoints also test faults within acquisition/enumeration.
3. After validation: predecessor preserved, abort recorded.
4. During synchronization: interruption inside SQLite transaction before its commit; rollback of witness insertion, predecessor preserved.
5. Before lock-in: predecessor preserved.
6. After lock-in: successor authoritative; interrupted completion reported; abrupt restart recovers successor.
7. Modify candidate after validation: altered witness/candidate rejected, even with recomputed record hash; session blocked.
8. Replay obsolete acknowledgment: rejected; unresolved witness retained; session blocked.
9. Competing candidates: rejected during active transaction.
10. Corrupt witness: rejected; independent auditor and startup reject corrupt record.
11. Lost synchronization acknowledgment: no promotion.
12. Duplicate commit: obsolete predecessor rejected without new record.
13. Discard failure: incomplete history retained, further promotion blocked; intact journal restarted and reconciled.
14. Restart incomplete history: abrupt process exit; predecessor recovered, explicit ABORT appended.

Additional tests: six-point abrupt exit matrix (before intent, construction entry, after validation, in-flight synchronization, before lock-in, after lock-in); external target substitution before lock-in; cooperating persistent second owner rejection; successful history/reopen; default no filesystem write. Witness oracle is separate source code and independently reconstructs head; it does not use the application's replay implementation.

## Development evidence and limits

Initial smoke pass emitted SQLite connection ResourceWarnings; added journal finalizer/close path before final tests. DEVELOPMENT_SMOKE.txt retains those warnings and the original pass transcript. TRANSACTION_INITIAL.txt retains the initial 19-test direct run; intermediate source snapshots were not retained. Only final supervised results count toward final acceptance. Temporary fixtures from supervised tests were deleted; raw rows from six supplementary reproductions are retained in witness_evidence. R5 source archive untouched, baseline hash recorded. Source patch and R5 application copy supplied.

Hardwalls retained: Windows/macOS unsupported/unverified, uninterruptible kernel I/O, network stalls, external mutation after sequential final validation and before/after COMMIT, persistent resource identity/inode reuse, OS containment, supervisor forced termination and PID races, aggregate resource exhaustion, complete Unicode rendering. Runtime authority is not a separate protected process. Hash chains do not authenticate data or prove absence of truncation/full-history replacement; live checks bind current transaction and tail, not a full historical scan at each commit. Existing empty/truncated or replaced journal can be mistaken for a new journal; independently anchored genesis and exclusive provisioning remain open. SQLite persistence depends on filesystem/device guarantees; no power-loss, disk-full, I/O-error campaign or malicious same-process tampering assurance. Journal storage and replay are unbounded; default memory journal grows with commits. Persistent single-owner lock requires cooperating clients and a trusted local path; path substitution/non-cooperating writes not prevented. No automatic restoration of external files. History records can include sensitive paths and metadata. Startup requires original genesis directory/identity; if unavailable, fail closed rather than reconstruct external resources. If SQL commit outcome ambiguous or projection interrupted, reconcile on restart; no automatic in-process recovery claim. No performance/production certification.
