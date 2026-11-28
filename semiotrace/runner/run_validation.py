#!/usr/bin/env python3
"""SSMI whole-bearer validation harness.

Zero-dependency CLI with two input modes:
  1. Fixture definition -> structural fixture validation.
  2. Candidate result    -> grade candidate against referenced fixture.

The mode is auto-detected from the JSON document shape.
"""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = ROOT / "fixtures"
MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_JSON_DEPTH = 64
MAX_JSON_NODES = 100_000
MAX_LIST_ITEMS = 10_000
MAX_STRING_CHARS = 1_048_576
MAX_FIXTURE_ID_CHARS = 128
MAX_DIAGNOSTIC_CHARS = 4_096
MAX_DIAGNOSTIC_ITEMS = 100
FIXTURE_ID_PATTERN = re.compile(r"^[A-Z][A-Z0-9_-]{0,127}$")
FIXTURE_REQUIRED = {
    "fixture_id", "bearer", "expected", "forbidden_inferences",
    "required_unknowns", "properties",
}
CANDIDATE_REQUIRED = {
    "fixture_id", "claims", "unknowns", "provenance", "invariants",
}
INVARIANT_REQUIRED = {
    "raw_observation_preserved",
    "whole_bearer_preserved",
    "alternatives_preserved",
    "no_unobserved_as_observed",
    "scope_respected",
    "provenance_complete",
}
EXPECTED_LIST_FIELDS = {
    "observations", "structures", "symbols", "signs", "messages",
    "implications", "provenance",
}
EXPECTED_CLAIM_FIELD_ORDER = (
    "observations", "structures", "symbols", "signs", "messages",
    "implications",
)
EXPECTED_CLAIM_FIELDS = set(EXPECTED_CLAIM_FIELD_ORDER)
STRUCTURED_LEVELS = {
    "ANALYSIS", "SYMBOL", "SIGN", "MESSAGE", "IMPLICATION",
}
INTERPRETATION_REQUIRED = {
    "schema_version", "engine_version", "bearer", "bearer_sha256",
    "observations", "occurrences", "history", "rules", "candidates",
    "assessments", "alternatives", "provenance_records", "completeness",
    "validation",
}
STRUCTURED_RECORD_REQUIRED = {
    "observations": {"id", "segment", "start", "end", "text", "kind"},
    "occurrences": {
        "id", "segment", "start", "end", "text", "role", "family_id",
        "family_value", "rule_id", "scope", "dependency_ids",
        "completeness", "status",
    },
    "history": {
        "id", "segment", "start", "end", "text", "state", "effective",
        "supersedes_ids", "rule_id", "scope", "dependency_ids",
        "completeness", "status",
    },
    "rules": {
        "id", "source", "scope", "evidence_ids", "authority",
        "convention_status",
    },
    "candidates": {
        "id", "value", "level", "rule_id", "scope", "dependency_ids",
        "completeness", "status", "truth_assessment",
    },
    "assessments": {
        "id", "value", "level", "rule_id", "scope", "dependency_ids",
        "completeness", "status", "truth_assessment",
    },
    "alternatives": {
        "id", "value", "level", "rule_id", "scope", "dependency_ids",
        "completeness", "status", "truth_assessment",
    },
    "provenance_records": {
        "id", "value", "level", "rule_id", "scope", "dependency_ids",
        "completeness", "status", "truth_assessment",
    },
}


def emit(obj, *, stream=sys.stdout):
    print(json.dumps(obj, indent=2), file=stream)


def bounded_text(value, limit=MAX_DIAGNOSTIC_CHARS):
    text = str(value)
    if len(text) <= limit:
        return text, False
    marker = "...[truncated]"
    return text[: max(0, limit - len(marker))] + marker, True


def bounded_details(value, depth=0):
    """Bound diagnostic structure without copying arbitrary bearer content."""
    if depth >= 8:
        return "[diagnostic depth truncated]"
    if isinstance(value, str):
        return bounded_text(value)[0]
    if isinstance(value, dict):
        items = list(value.items())
        result = {
            bounded_text(key, 256)[0]: bounded_details(item, depth + 1)
            for key, item in items[:MAX_DIAGNOSTIC_ITEMS]
        }
        if len(items) > MAX_DIAGNOSTIC_ITEMS:
            result["_truncated_items"] = len(items) - MAX_DIAGNOSTIC_ITEMS
        return result
    if isinstance(value, (list, tuple)):
        result = [bounded_details(item, depth + 1)
                  for item in value[:MAX_DIAGNOSTIC_ITEMS]]
        if len(value) > MAX_DIAGNOSTIC_ITEMS:
            result.append(f"[{len(value)-MAX_DIAGNOSTIC_ITEMS} items truncated]")
        return result
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return bounded_text(type(value).__name__)[0]


def fail(message, *, details=None, code=2):
    payload = {"pass": False, "error": bounded_text(message)[0]}
    if details:
        payload["details"] = bounded_details(details)
    emit(payload, stream=sys.stderr)
    raise SystemExit(code)


class DuplicateKeyError(ValueError):
    pass


def reject_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise DuplicateKeyError(key)
        obj[key] = value
    return obj


def reject_nonfinite(value):
    raise ValueError(f"non-standard JSON constant {value!r}")


def enforce_json_limits(obj):
    """Iteratively enforce the declared synthetic-harness JSON limits."""
    nodes = 0
    stack = [(obj, 1)]
    while stack:
        value, depth = stack.pop()
        nodes += 1
        if nodes > MAX_JSON_NODES:
            raise ValueError(f"JSON node limit exceeded ({MAX_JSON_NODES})")
        if depth > MAX_JSON_DEPTH:
            raise ValueError(f"JSON depth limit exceeded ({MAX_JSON_DEPTH})")
        if isinstance(value, str):
            if len(value) > MAX_STRING_CHARS:
                raise ValueError(f"JSON string limit exceeded ({MAX_STRING_CHARS} characters)")
        elif isinstance(value, list):
            if len(value) > MAX_LIST_ITEMS:
                raise ValueError(f"JSON list limit exceeded ({MAX_LIST_ITEMS} items)")
            stack.extend((item, depth + 1) for item in reversed(value))
        elif isinstance(value, dict):
            for key, item in reversed(list(value.items())):
                nodes += 1
                if nodes > MAX_JSON_NODES:
                    raise ValueError(f"JSON node limit exceeded ({MAX_JSON_NODES})")
                if len(key) > MAX_STRING_CHARS:
                    raise ValueError(f"JSON object-key limit exceeded ({MAX_STRING_CHARS} characters)")
                stack.append((item, depth + 1))


def load_json(path: Path):
    try:
        size = path.stat().st_size
    except FileNotFoundError:
        fail("input file not found", details={"path": str(path)})
    except OSError as exc:
        fail("unable to read input file", details={"path": str(path), "reason": str(exc)})
    if size > MAX_INPUT_BYTES:
        fail(
            "input file exceeds synthetic-harness size limit",
            details={"path": str(path), "bytes": size, "maximum_bytes": MAX_INPUT_BYTES},
        )
    try:
        data = path.read_bytes()
    except OSError as exc:
        fail("unable to read input file", details={"path": str(path), "reason": str(exc)})
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        fail(
            "input is not valid UTF-8",
            details={"path": str(path), "byte_offset": exc.start, "reason": exc.reason},
        )
    try:
        obj = json.loads(
            text,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonfinite,
        )
    except DuplicateKeyError as exc:
        key = bounded_text(exc.args[0], 256)[0] if exc.args else "[unknown]"
        fail("input contains a duplicate JSON object key",
             details={"path": str(path), "key": key})
    except json.JSONDecodeError as exc:
        fail(
            "input is not valid JSON",
            details={"path": str(path), "line": exc.lineno, "column": exc.colno, "reason": exc.msg},
        )
    except (ValueError, RecursionError) as exc:
        fail("input JSON is not supported", details={"path": str(path), "reason": str(exc)})
    try:
        enforce_json_limits(obj)
    except ValueError as exc:
        fail("input JSON exceeds synthetic-harness limits",
             details={"path": str(path), "reason": str(exc)})
    if not isinstance(obj, dict):
        fail("top-level JSON value must be an object", details={"path": str(path)})
    return obj


def fixture_id_error(value):
    if not isinstance(value, str) or not value:
        return "fixture_id must be a non-empty string"
    if len(value) > MAX_FIXTURE_ID_CHARS:
        return f"fixture_id must be at most {MAX_FIXTURE_ID_CHARS} characters"
    if not FIXTURE_ID_PATTERN.fullmatch(value):
        return "fixture_id must match ^[A-Z][A-Z0-9_-]{0,127}$"
    return None


def detect_document_type(obj):
    keys = set(obj)
    complete_fixture = FIXTURE_REQUIRED.issubset(keys)
    complete_candidate = CANDIDATE_REQUIRED.issubset(keys)
    if complete_fixture and complete_candidate:
        return "ambiguous"
    if complete_fixture:
        return "fixture"
    if complete_candidate:
        return "candidate_result"
    # Helpful partial detection for clearer diagnostics.
    if "expected" in keys or "bearer" in keys or "forbidden_inferences" in keys:
        return "fixture"
    if "claims" in keys or "invariants" in keys or "unknowns" in keys:
        return "candidate_result"
    return "unknown"


def unique_values(values):
    """Return first-occurrence order without allowing duplicates to affect scores."""
    return list(dict.fromkeys(values))


def duplicate_values(values):
    seen = set()
    duplicates = []
    for value in values:
        if value in seen and value not in duplicates:
            duplicates.append(value)
        seen.add(value)
    return duplicates


def semantic_level(value):
    """Level mapping shared by the structured prototype result contract."""
    prefix = value.split(":", 1)[0]
    if prefix == "implication":
        return "IMPLICATION"
    if prefix.startswith("message"):
        return "MESSAGE"
    if prefix == "sign":
        return "SIGN"
    if prefix.startswith(("symbol", "raw_symbol", "raw_run", "tokenization", "operator", "fixity")):
        return "SYMBOL"
    return "ANALYSIS"


def validate_fixture_structure(f):
    errors = []
    missing = sorted(FIXTURE_REQUIRED - set(f))
    if missing:
        errors.append(f"missing required fixture fields: {', '.join(missing)}")

    if "fixture_id" in f:
        error = fixture_id_error(f["fixture_id"])
        if error:
            errors.append(error)
    if "bearer" in f and not isinstance(f["bearer"], dict):
        errors.append("bearer must be an object")
    elif isinstance(f.get("bearer"), dict):
        if "kind" not in f["bearer"]:
            errors.append("bearer.kind is required")
        elif not isinstance(f["bearer"]["kind"], str) or not f["bearer"]["kind"]:
            errors.append("bearer.kind must be a non-empty string")
        if "source" not in f["bearer"]:
            errors.append("bearer.source is required")
        else:
            source = f["bearer"]["source"]
            if not (isinstance(source, str) or (
                    isinstance(source, list) and source and
                    all(isinstance(item, str) for item in source))):
                errors.append("bearer.source must be text or a non-empty array of text segments")
        if "completeness" in f["bearer"] and not isinstance(f["bearer"]["completeness"], str):
            errors.append("bearer.completeness must be a string")

    if "expected" in f:
        expected = f["expected"]
        if not isinstance(expected, dict):
            errors.append("expected must be an object")
        else:
            missing_expected = sorted(EXPECTED_LIST_FIELDS - set(expected))
            if missing_expected:
                errors.append("missing expected.* fields: " + ", ".join(missing_expected))
            unexpected_fields = sorted(set(expected) - EXPECTED_LIST_FIELDS)
            if unexpected_fields:
                errors.append("unexpected expected.* fields: " + ", ".join(unexpected_fields))
            for key, value in expected.items():
                if key in EXPECTED_LIST_FIELDS and not isinstance(value, list):
                    errors.append(f"expected.{key} must be an array")
                elif key in EXPECTED_LIST_FIELDS and any(not isinstance(x, str) for x in value):
                    errors.append(f"expected.{key} entries must be strings")

    for key in ("forbidden_inferences", "required_unknowns", "properties"):
        if key in f:
            if not isinstance(f[key], list):
                errors.append(f"{key} must be an array")
            elif any(not isinstance(x, str) for x in f[key]):
                errors.append(f"{key} entries must be strings")

    if "title" in f and not isinstance(f["title"], str):
        errors.append("title must be a string")
    if "notes" in f:
        if not isinstance(f["notes"], list):
            errors.append("notes must be an array")
        elif any(not isinstance(x, str) for x in f["notes"]):
            errors.append("notes entries must be strings")
    return errors


def validate_candidate_structure(c):
    errors = []
    missing = sorted(CANDIDATE_REQUIRED - set(c))
    if missing:
        errors.append(f"missing required candidate fields: {', '.join(missing)}")
    if "fixture_id" in c:
        error = fixture_id_error(c["fixture_id"])
        if error:
            errors.append(error)
    for key in ("claims", "unknowns", "provenance"):
        if key in c:
            if not isinstance(c[key], list):
                errors.append(f"{key} must be an array")
            elif any(not isinstance(x, str) for x in c[key]):
                errors.append(f"{key} entries must be strings")
    if "invariants" in c:
        inv = c["invariants"]
        if not isinstance(inv, dict):
            errors.append("invariants must be an object")
        else:
            missing_inv = sorted(INVARIANT_REQUIRED - set(inv))
            if missing_inv:
                errors.append("missing invariant fields: " + ", ".join(missing_inv))
            for key, value in inv.items():
                if key in INVARIANT_REQUIRED and not isinstance(value, bool):
                    errors.append(f"invariants.{key} must be boolean")
    if 'interpretation' in c:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from engine.trace import inspect_result
        try:
            errors.extend(inspect_result(c))
        except (KeyError, TypeError, ValueError, RecursionError) as exc:
            errors.append('malformed interpretation graph: ' + str(exc))
        graph = c.get('interpretation')
        if isinstance(graph, dict):
            missing_graph_fields = sorted(INTERPRETATION_REQUIRED - set(graph))
            if missing_graph_fields:
                errors.append(
                    "missing required interpretation fields: "
                    + ", ".join(missing_graph_fields)
                )
            for collection, required_fields in STRUCTURED_RECORD_REQUIRED.items():
                nodes = graph.get(collection, [])
                if not isinstance(nodes, list):
                    continue
                for index, node in enumerate(nodes):
                    if not isinstance(node, dict):
                        continue
                    missing_node_fields = sorted(required_fields - set(node))
                    if missing_node_fields:
                        errors.append(
                            f"missing required {collection}[{index}] fields: "
                            + ", ".join(missing_node_fields)
                        )
            for collection in ('candidates', 'assessments', 'alternatives', 'provenance_records'):
                nodes = graph.get(collection, [])
                if not isinstance(nodes, list):
                    continue
                for node in nodes:
                    if not isinstance(node, dict):
                        continue
                    for text_field in ('status', 'truth_assessment'):
                        if not isinstance(node.get(text_field), str):
                            errors.append(
                                f"{collection} {text_field} must be a string"
                            )
                    value = node.get('value')
                    level = node.get('level')
                    if not isinstance(level, str) or level not in STRUCTURED_LEVELS:
                        errors.append(
                            f"{collection} candidate level must be one of: "
                            + ", ".join(sorted(STRUCTURED_LEVELS))
                        )
                        continue
                    if isinstance(value, str) and level != semantic_level(value):
                        errors.append(
                            f"{collection} candidate level does not match value: "
                            f"{value!r} requires {semantic_level(value)}, found {level}"
                        )
    return errors


def fixture_path(fid):
    error = fixture_id_error(fid)
    if error:
        fail("unsafe fixture_id", details={"fixture_id": bounded_text(fid, 256)[0],
                                           "reason": error})
    root = FIXTURES_DIR.resolve()
    candidate = (root / f"{fid.lower()}.json").resolve()
    if candidate.parent != root:
        fail("unsafe fixture_id", details={"reason": "resolved path leaves fixtures directory"})
    return candidate


def load_fixture(fid):
    p = fixture_path(fid)
    if not p.exists():
        fail("unknown fixture_id", details={"fixture_id": fid, "expected_path": str(p)})
    f = load_json(p)
    errors = validate_fixture_structure(f)
    if errors:
        fail("referenced fixture is structurally invalid", details={"fixture_id": fid, "errors": errors})
    if f.get("fixture_id") != fid:
        fail(
            "fixture identity mismatch",
            details={"requested_fixture_id": fid, "loaded_fixture_id": f.get("fixture_id"), "path": str(p)},
        )
    return f


def validate_fixture_document(f, source_path):
    errors = validate_fixture_structure(f)
    expected = f.get("expected", {}) if isinstance(f.get("expected"), dict) else {}
    summary = {
        "expected_observations": len(expected.get("observations", [])),
        "expected_structures": len(expected.get("structures", [])),
        "expected_symbols": len(expected.get("symbols", [])),
        "expected_signs": len(expected.get("signs", [])),
        "expected_messages": len(expected.get("messages", [])),
        "expected_implications": len(expected.get("implications", [])),
        "expected_provenance_items": len(expected.get("provenance", [])),
        "forbidden_inferences": len(f.get("forbidden_inferences", [])) if isinstance(f.get("forbidden_inferences"), list) else 0,
        "required_unknowns": len(f.get("required_unknowns", [])) if isinstance(f.get("required_unknowns"), list) else 0,
        "properties": len(f.get("properties", [])) if isinstance(f.get("properties"), list) else 0,
    }
    report = {
        "document_type": "fixture",
        "fixture_id": f.get("fixture_id"),
        "source": str(source_path),
        "pass": not errors,
        "errors": errors,
        "summary": summary,
        "note": "Fixture definitions are test specifications. They are structurally validated here; they are not graded as candidate outputs.",
    }
    emit(report)
    raise SystemExit(0 if not errors else 2)


def _evaluation_error(message, *, source_path=None, errors=None):
    details = {}
    if source_path is not None:
        details["source"] = str(source_path)
    if errors:
        details["errors"] = errors
    report = {"pass": False, "error": bounded_text(message)[0]}
    if details:
        report["details"] = bounded_details(details)
    return report, 2


def evaluate_candidate_against_fixture(c, f, source_path="<memory>"):
    """Pure CandidateResult grading used by both the CLI and mutation tests."""
    errors = validate_candidate_structure(c)
    if errors:
        return _evaluation_error(
            "candidate result is structurally invalid",
            source_path=source_path,
            errors=errors,
        )

    fixture_errors = validate_fixture_structure(f)
    if fixture_errors:
        return _evaluation_error(
            "referenced fixture is structurally invalid",
            source_path=source_path,
            errors=fixture_errors,
        )
    if f.get("fixture_id") != c.get("fixture_id"):
        return _evaluation_error(
            "fixture identity mismatch",
            source_path=source_path,
            errors=[
                f"candidate fixture_id {c.get('fixture_id')!r} does not match "
                f"fixture fixture_id {f.get('fixture_id')!r}"
            ],
        )
    if 'interpretation' in c:
        from engine.trace import inspect_result
        source_errors = inspect_result(c, f['bearer'])
        if source_errors:
            return _evaluation_error(
                "candidate result source does not match fixture",
                source_path=source_path,
                errors=source_errors,
            )
    expected_claims = unique_values([
        value
        for field in EXPECTED_CLAIM_FIELD_ORDER
        for value in f["expected"][field]
    ])
    expected_provenance = unique_values(f["expected"]["provenance"])
    required_unknowns = unique_values(f["required_unknowns"])
    forbidden_requirements = unique_values(f["forbidden_inferences"])
    claims = set(c["claims"])
    provenance = set(c["provenance"])
    unknowns = set(c["unknowns"])

    missing_claims = [value for value in expected_claims if value not in claims]
    missing_provenance = [value for value in expected_provenance if value not in provenance]
    missing = missing_claims + missing_provenance
    misclassified = []
    for value in missing_claims:
        if value in provenance:
            misclassified.append({
                "value": value,
                "required_channel": "claims",
                "present_channel": "provenance",
            })
    for value in missing_provenance:
        if value in claims:
            misclassified.append({
                "value": value,
                "required_channel": "provenance",
                "present_channel": "claims",
            })
    forbidden = [value for value in forbidden_requirements if value in claims]
    missing_unknowns = [value for value in required_unknowns if value not in unknowns]
    invariant_failures = [k for k in sorted(INVARIANT_REQUIRED) if not c["invariants"].get(k, False)]

    passed = not (missing or forbidden or missing_unknowns or invariant_failures)
    structured = "interpretation" in c

    def recall(required, absent):
        return round(1 - len(absent) / len(required), 4) if required else 1.0

    declared_provenance = 1.0 if c["invariants"].get("provenance_complete") else 0.0
    declared_source = 1.0 if (
        c["invariants"].get("raw_observation_preserved")
        and c["invariants"].get("whole_bearer_preserved")
        and c["invariants"].get("no_unobserved_as_observed")
    ) else 0.0
    report = {
        "document_type": "candidate_result",
        "source": str(source_path),
        "fixture_id": c["fixture_id"],
        "pass": passed,
        "missing_required": missing,
        "missing_required_claims": missing_claims,
        "missing_required_provenance": missing_provenance,
        "misclassified_required": misclassified,
        "forbidden_present": forbidden,
        "missing_required_unknowns": missing_unknowns,
        "invariant_failures": invariant_failures,
        "duplicate_input_values": {
            "claims": duplicate_values(c["claims"]),
            "unknowns": duplicate_values(c["unknowns"]),
            "provenance": duplicate_values(c["provenance"]),
        },
        "verification": {
            "evidence_mode": "structured_verified" if structured else "flat_self_declared",
            "structured_trace_present": structured,
            "structural_verification": "PASS" if structured else "NOT_AVAILABLE",
            "invariants": "STRUCTURALLY_VERIFIED" if structured else "SELF_DECLARED",
        },
        "scores": {
            "required_claim_recall": recall(expected_claims, missing_claims),
            "required_provenance_recall": recall(expected_provenance, missing_provenance),
            "required_unknown_recall": recall(required_unknowns, missing_unknowns),
            "overreach_count": len(forbidden),
            "ambiguity_retention": 1.0 if not missing_unknowns else 0.0,
            "provenance_completeness": declared_provenance if structured else None,
            "source_preservation": declared_source if structured else None,
            "declared_provenance_completeness": declared_provenance,
            "declared_source_preservation": declared_source,
        },
    }
    return report, 0 if passed else 1


def grade_candidate(c, source_path):
    errors = validate_candidate_structure(c)
    if errors:
        fail("candidate result is structurally invalid",
             details={"source": str(source_path), "errors": errors})
    f = load_fixture(c["fixture_id"])
    report, exit_code = evaluate_candidate_against_fixture(c, f, source_path)
    if exit_code == 2:
        emit(report, stream=sys.stderr)
        raise SystemExit(2)
    emit(report)
    raise SystemExit(exit_code)


def main():
    if len(sys.argv) != 2 or sys.argv[1] in {"-h", "--help"}:
        print(
            "usage: python runner/run_validation.py <fixture.json|candidate-result.json>\n\n"
            "The input type is auto-detected:\n"
            "  fixture definition  -> structural validation\n"
            "  candidate result     -> graded against fixtures/<fixture_id>.json\n"
        )
        raise SystemExit(0 if len(sys.argv) == 2 else 2)

    path = Path(sys.argv[1])
    obj = load_json(path)
    doc_type = detect_document_type(obj)
    if doc_type == "fixture":
        validate_fixture_document(obj, path)
    if doc_type == "candidate_result":
        grade_candidate(obj, path)
    if doc_type == "ambiguous":
        fail(
            "ambiguous JSON document type",
            details={
                "source": str(path),
                "reason": "input satisfies both fixture and candidate-result required field sets",
            },
        )
    fail(
        "unable to determine JSON document type",
        details={
            "source": str(path),
            "expected_fixture_fields": sorted(FIXTURE_REQUIRED),
            "expected_candidate_fields": sorted(CANDIDATE_REQUIRED),
        },
    )


if __name__ == "__main__":
    main()
