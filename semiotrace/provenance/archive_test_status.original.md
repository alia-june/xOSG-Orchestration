# TEST STATUS AT ARCHIVE TIME

Target tree: `03_SOURCE_TREES/ssmi_v020`

Commands executed from the active runtime:

- `python tests/self_test.py` → PASS
- `python tests/coverage_test.py` → PASS
- `python tests/symbol_depth_test.py` → PASS
- `timeout 20s python tests/minimal_engine_test.py` → TIMEOUT / exit 124

Because the engine test timed out, this archive does **not** claim that the v0.2.0 minimal interpreter passes its regression suite.

The timeout is preserved as an unresolved development finding rather than being patched or suppressed during archive creation.
