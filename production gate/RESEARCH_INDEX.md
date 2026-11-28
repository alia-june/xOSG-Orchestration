# Research index and reproduction

## Upstream source

- [Operations contract, pinned historical source](https://github.com/alia-june/ethical-and-intellectual-theory/blob/62e577b7935c94f04392884e92ebb90510a798d2/blue-prints/gates/xOSG-1_OPERATIONS_CONTRACT.md)
- [Original research files, pinned historical source](https://github.com/alia-june/ethical-and-intellectual-theory/tree/62e577b7935c94f04392884e92ebb90510a798d2/blue-prints/gates/xosg-1-research-2026-11-26)

## Local research lineage

The archives preserve the original source, reports and ledgers byte-for-byte. They overlap intentionally; do not add their reported check counts as though independent or disjoint. Use Python 3.9+ and the individual archive instructions (some suites may require a newer Python version; SQLite is required for H09). Extract into a temporary workspace rather than altering historical copies. The local code is research-only, and should be inspected before execution.

| Research family | Latest archived evidence | Scope |
|---|---|---|
| R4 | R4-04 | Serialization, trust, recovery and effect containment |
| H01–H09 | Recovery v0.4.0 | Recorded 113,013 matching checks; 37 source mutations and one split-transaction negative control |
| IR-01–IR-07X | Atlas v0.6.0 | Latest tranche 32,536 matching checks; 14 selected mutations detected; preserved earlier atlas baselines |
| NG and transmigration | Conceptual synthesis only | No executable or proof claim |

To reproduce, verify the archive's own `SHA256SUMS` where provided before running. Latest atlas: `python -B test_divergence.py`. Latest recovery: `python -B run_all_h09.py`. For other versions consult the included README. Original archived run reports are historical evidence, not independent certifications. Concurrent scheduling can vary.

## Archive inventory

- [xosg1-interlock-atlas-v0.1.0.zip](research-archives/xosg1-interlock-atlas-v0.1.0.zip)
- [xosg1-interlock-atlas-v0.2.0.zip](research-archives/xosg1-interlock-atlas-v0.2.0.zip)
- [xosg1-interlock-atlas-v0.3.0.zip](research-archives/xosg1-interlock-atlas-v0.3.0.zip)
- [xosg1-interlock-atlas-v0.4.0.zip](research-archives/xosg1-interlock-atlas-v0.4.0.zip)
- [xosg1-interlock-atlas-v0.5.0.zip](research-archives/xosg1-interlock-atlas-v0.5.0.zip)
- [xosg1-interlock-atlas-v0.6.0.zip](research-archives/xosg1-interlock-atlas-v0.6.0.zip)
- [xosg1-r4-02-research.zip](research-archives/xosg1-r4-02-research.zip)
- [xosg1-r4-03-research.zip](research-archives/xosg1-r4-03-research.zip)
- [xosg1-r4-04-research.zip](research-archives/xosg1-r4-04-research.zip)
- [xosg1-r4-research.zip](research-archives/xosg1-r4-research.zip)
- [xosg1-recovery-test-suite-v0.1.0.zip](research-archives/xosg1-recovery-test-suite-v0.1.0.zip)
- [xosg1-recovery-test-suite-v0.2.0.zip](research-archives/xosg1-recovery-test-suite-v0.2.0.zip)
- [xosg1-recovery-test-suite-v0.3.0.zip](research-archives/xosg1-recovery-test-suite-v0.3.0.zip)
- [xosg1-recovery-test-suite-v0.4.0.zip](research-archives/xosg1-recovery-test-suite-v0.4.0.zip)
