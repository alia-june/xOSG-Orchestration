# Slash Navigator

**Version 2.0.4 · R6 research preview · Linux-tested**

Slash Navigator is a small, keyboard-driven Python terminal application for moving through a directory hierarchy. It uses the forward slash to navigate upward and the backslash to navigate downward, with the command line positioned at the vertical midpoint of the terminal.

It also serves as a practical research implementation of deterministic race testing, tentative state mutation, synchronized commitment, and historical verification. The application is intentionally small so that these mechanisms can be examined independently of a complex workload.

## Interface

```text
/  directories in parent

   archive
   projects
   workspace

>  \src_

\  directories in current directory

   docs
   src
   tests

   Tab complete | Enter navigate | F5 refresh | Esc
```

Illustrative layout; the directory listings depend on the current filesystem and command.

| Command | Action |
| --- | --- |
| `/` | Move into the parent directory. |
| `//` | Move upward two levels. Additional slashes ascend farther. |
| `/name` | Search for a directory in the parent directory. |
| `//name` | Search for a directory two levels above the current directory. |
| `\name` | Search for a child directory. |
| `Tab` / `Shift+Tab` | Complete or cycle through matching names. |
| Arrow keys | Change the selected match. |
| `Enter` | Validate and commit the selected navigation operation. |
| `F5` | Refresh directory observations. |
| `Esc` | Clear the command or exit when the command is empty. |
| `Ctrl+C` | Interrupt and exit. |

Typing previews a destination; it does not itself commit navigation.

## Getting started

The R6 application uses Python 3, its standard library (including `curses` and `sqlite3`), and POSIX directory-descriptor operations. No third-party Python package is required for the tested Linux configuration.

From the extracted source directory:

```sh
python3 -B slash_navigator.py
```

To specify an initial directory:

```sh
python3 -B slash_navigator.py /path/to/start
```

Check the application version:

```sh
python3 -B slash_navigator.py --version
```

The navigator does not change the launching shell's working directory. On normal exit it emits an escaped, human-readable representation of the selected path, subject to final validation. Treat this path as advisory, not as a shell command or a durable resource handle.

R6 fails closed when the required directory-descriptor operations are unavailable. Native Windows navigation is not supported by this revision; macOS compatibility has not been verified.

## Design principles

- Preserve the last authoritative state while constructing a tentative successor.
- Record intent before attempting promotion.
- Bind navigation to observed resource identity and the current intent generation.
- Require validation and synchronized witness evidence before commitment.
- Reject obsolete acknowledgments, competing requests and invalid candidates.
- Retain failure history rather than silently accepting a substituted resource.
- Test transition boundaries deliberately instead of relying solely on random scheduling.

### Tentative mutation and lock-in

```text
               authoritative predecessor
                         |
                  record intent
                         |
                construct candidate
                         |
                 seal and validate
                         |
               synchronize witness
                         |
                verify acknowledgment
                         |
                    revalidate
                         |
                    final gate
                    /        \
                  deny       allow
                   |           |
                 abort       commit
                   |           |
             preserve S0   promote S1
```

The authoritative state changes only when the journal's `COMMIT` record is committed. An invalid tentative candidate is abandoned without replacing the predecessor. If interruption occurs after commitment, restart reconciliation must recover the committed successor rather than discard it.

This distinction reduces the need for authoritative-state rollback. It does not eliminate recovery requirements when storage, publication, or the underlying filesystem fails.

### Historical witness

The journal uses hash-linked records to represent transaction history:

| Record | Purpose |
| --- | --- |
| `GENESIS` | Establish the initial authoritative state. |
| `INTENT` | Record the proposed transition. |
| `VALIDATED` | Bind the sealed candidate and its digest. |
| `SYNC` | Record synchronized witness evidence. |
| `COMMIT` | Promote a validated successor. |
| `ABORT` | Record abandonment without promoting the candidate. |

An independent test auditor reconstructs the authoritative head without using the application's replay implementation. Runtime commitment and filesystem validation still share the application's process and trust domain. The auditor is not an independently protected runtime authority.

A hash chain supports consistency checking; it does not authenticate its own origin or independently establish that history has not been truncated or replaced.

## Optional persistent history

The default journal is an in-memory SQLite database. Ordinary navigation does not write to the filesystem being navigated. In-memory history is not durable across process termination.

Persistent journaling is explicitly opt-in:

```sh
python3 -B slash_navigator.py /path/to/start \
    --journal /path/to/trusted/storage/navigation.db
```

Use a trusted local storage location outside the navigated test tree. Persistent mode writes a database and may create transient SQLite rollback-journal files. It records directory paths and metadata; treat this database as private data and do not publish it without review.

Restart with the same original starting directory and journal path to reconcile history. The original genesis and recovered resource must remain verifiable. A cooperating second journal owner is rejected. No external directories or deleted files are restored by this mechanism.

Persistent mode uses SQLite `FULL` synchronous mode and `DELETE` journal mode. Actual physical durability depends on the operating system, filesystem and storage device.

## Validation and adversarial testing

The R6 test suite extends the preserved R5 baseline with deterministic checkpoint injection, transaction interruption tests, and a separate historical witness auditor. The supervisor requires a fixed inventory of test identities and checks source integrity, observed descendant cleanup and staging residue.

Recorded final R6 results:

| Verification | Recorded result |
| --- | ---: |
| Mandatory application tests per pass | 83 |
| Completed supervised passes | 2 |
| Application test executions | 166/166 passed |
| Supervisor, checkpoint and auditor self-tests | 23/23 passed |
| Randomized navigation operations | 200,000 |
| Independent action-model operations | 40,000 |
| Exhaustive viewport checks | 158,000 |
| Deterministic race-matrix injections | 60/60 passed |
| Abrupt process exits in supervised tests | 14 |
| Additional retained crash witness captures | 6/6 passed |
| Distinct deterministic seeds | 40 |
| Skipped mandatory tests | 0 |
| Observed residual subprocesses | 0 |

These are recorded Linux test results, not formal proof or production certification. Repeated test executions are not counts of distinct defects or unique test cases.

### Fault-injection coverage

The mandatory transaction tests cover the following boundaries:

| Fault | Required disposition |
| --- | --- |
| Interrupt before intent recording | Preserve predecessor. |
| Interrupt at construction entry | Abandon candidate. |
| Interrupt after validation | Preserve predecessor. |
| Interrupt during synchronization | Reject incomplete witness insertion. |
| Interrupt before lock-in | Preserve predecessor. |
| Interrupt after lock-in | Reconcile committed successor. |
| Modify candidate after validation | Reject and block further promotion. |
| Replay obsolete acknowledgment | Reject. |
| Submit competing candidates | Reject competing transaction. |
| Corrupt witness record | Reject promotion or restart. |
| Lose synchronization acknowledgment | Withhold commitment. |
| Duplicate commitment request | Reject without duplicating commitment. |
| Fail during discard | Preserve incomplete history and block promotion. |
| Restart with incomplete history | Reconcile intact history to the predecessor. |

All fourteen requested fault cases passed within the recorded test scope. Construction interruption was injected at entry; inherited R5 checkpoints additionally cover resource acquisition and enumeration. External directory replacement, removal, symlink redirection and other filesystem races are exercised at deterministic checkpoints.

### Reproduce the tests

Run from the complete R6 source and harness distribution on a suitable Linux test system. Use a disposable testing environment; the supervisor is not a security sandbox. Review the code before executing it.

```sh
python3 -B test_supervisor.py
python3 -B test_gate.py
python3 -B test_witness_audit.py

python3 -B run_hammer.py \
    --repeat 2 \
    --seed-start 2240 \
    --timeout 120 \
    --output local-evidence

python3 -B capture_witness.py local-witness-evidence
```

Choose fresh output directories for subsequent runs. To reproduce the final recorded seed ranges, use `--seed-start 2200` with `--repeat 2`.

## Repository structure

| File | Responsibility |
| --- | --- |
| `slash_navigator.py` | Navigator, terminal interface and transaction controller. |
| `test_navigator.py` | Original behavioral regression tests. |
| `hammer.py`, `expanded.py` | Adversarial and model-based tests. |
| `race_gate.py`, `race_tests.py` | Deterministic checkpoint coordination and race injection. |
| `transaction_tests.py` | Tentative mutation, commitment and recovery tests. |
| `witness_audit.py` | Separate historical witness auditor. |
| `run_hammer.py`, `worker.py` | Supervised execution and test accounting. |
| `test_supervisor.py`, `test_gate.py`, `test_witness_audit.py` | Harness self-tests. |
| `capture_witness.py` | Synthetic crash witness capture. |
| `inventory.json` | Required test inventory. |
| `HAMMER_REPORT.md`, `R6_SUMMARY.json` | Recorded development findings and final validation. |
| `R6_APPLICATION.diff`, `r5_reference/` | Application changes and predecessor reference material. |

This public source preview includes the test harness, recorded summary and development report. Raw execution transcripts and historical witness captures are intentionally omitted to avoid disclosing environment-specific information. Reproduce the tests locally to generate independent evidence. The predecessor reference contains its application source and original manifest for provenance; it is not a complete predecessor distribution. Verify the public package against its own `SHA256SUMS.txt`.

## Known limitations and hardwalls

- Non-cooperating filesystem writers are not controlled by application locks. External changes can still occur between sequential final validation and commitment, or after commitment.
- Resource identity is not guaranteed permanent; inode reuse and other identity limitations remain.
- Timeouts do not guarantee interruption of blocked or uninterruptible kernel I/O. Network filesystem stalls and asynchronous filesystem workers remain unresolved.
- Runtime commitment authority is not separated from the application. The test supervisor does not provide OS-level containment or protection against untrusted code.
- Historical hashes lack independent external anchoring. Complete history replacement, truncation, empty-journal substitution and non-cooperating journal writers remain unresolved.
- Physical power loss, disk exhaustion, storage I/O failure campaigns and malicious same-process tampering have not been comprehensively validated.
- Journal growth and replay costs are unbounded in the current implementation. Aggregate resource exhaustion, supervisor interruption, PID races and complete Unicode rendering remain open.
- Native Windows and macOS operation have not been validated for R6. No cross-platform or production clearance is claimed.

## Project status

```text
application                 2.0.4
harness                     R6
predecessor                 R5 preserved
linux validation            passed within tested scope
independent test audit      implemented
independent runtime authority  open
external history anchoring     open
production clearance           not established
```

This is a research preview intended for inspection, experimentation and reproducible testing. It is not a certified security product, filesystem recovery utility, or execution sandbox.

The next proposed research boundary is independent runtime witness validation and externally anchored history, with narrowly scoped authority to withhold commitment.

## License

MIT. See [LICENSE](LICENSE). The copyright notice uses a collective project attribution rather than a personal name. This license applies to the Slash Navigator source preview, not to unrelated repository contents.
