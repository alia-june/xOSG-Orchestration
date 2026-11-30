# Gate build source retrieval kit

[Download the ZIP](xosg_gate_retrieval_kit.zip).

This research utility retrieves the 26 pinned source files for PG-RDG-01, including all 14 historical research archives, the upstream contract and the proof register. It creates a source bundle and retrieval receipt, not an operational gate implementation.

Requires Python 3.9+ (standard library only) and access to raw.githubusercontent.com. Extract the ZIP and run:

```powershell
py -3 .\download_gate_inputs.py
```

The output is `xosg_gate_build_sources.zip`. The script checks Git blob identity, the published SHA-256 manifest and top-level ZIP integrity/path safety. It refuses overwrites and does not execute downloaded code.

- Pinned orchestration revision: `669e5801e9b42f4341efeb5ea8767ebf7c1984a4`
- Pinned upstream contract revision: `62e577b7935c94f04392884e92ebb90510a798d2`
- Retrieval kit SHA-256: `15b935b3e23daff27898bad368bc95b59af3a098f8c4e0563b05cb8e2193aea0`

Local fixture validation was reported during preparation; end-to-end remote retrieval was not performed there. This is a supplementary research download, not part of the frozen PG-RDG-01 snapshot. No independent security or licensing assurance, runtime correspondence, Production Gate clearance or Alpha-Lock clearance is claimed. No new license is assigned by publication.
