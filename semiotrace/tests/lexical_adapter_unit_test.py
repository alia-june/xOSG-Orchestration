from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator, ValidationError


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from adapter import AdapterError, augment_candidate_result, canonical_digest, validate_envelope
from engine.minimal_interpreter import interpret


FIXTURES = ROOT / "integration-fixtures"
SCHEMAS = ROOT / "schemas"
FIXTURE_CASES = {
    "lex-001-single-record.json": "lexint-001-single-record",
    "lex-002-spelling-collision.json": "lexint-002-collision",
    "lex-003-explicit-conflict.json": "lexint-003-explicit-conflict",
    "lex-004-not-applicable.json": "lexint-004-not-applicable",
    "lex-005-unresolved.json": "lexint-005-unresolved",
    "lex-006-partial-evidence.json": "lexint-006-partial-evidence",
    "lex-007-forged-authority.json": "lexint-007-forged-authority",
    "lex-008-source-span-mismatch.json": "lexint-008-source-span-mismatch",
}
BEARER = {
    "kind": "static_text",
    "source": "NOTICE\nbank deposit\n|",
    "completeness": "COMPLETE",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def base_candidate() -> dict:
    return {
        "fixture_id": "LEX-BASE",
        "claims": [],
        "unknowns": [],
        "provenance": [],
        "invariants": {
            "raw_observation_preserved": True,
            "whole_bearer_preserved": True,
            "alternatives_preserved": True,
            "no_unobserved_as_observed": True,
            "scope_respected": True,
            "provenance_complete": True,
        },
        "interpretation": {
            "schema_version": "1.0",
            "engine_version": "adapter-test-base/0.1",
            "bearer": copy.deepcopy(BEARER),
            "bearer_sha256": canonical_digest(BEARER),
            "offset_unit": "Unicode code point; end exclusive; per source segment",
            "observations": [
                {"id": "o0-whole", "segment": 0, "start": 0, "end": 21, "text": BEARER["source"], "kind": "whole_segment"},
                {"id": "o0-line0", "segment": 0, "start": 0, "end": 7, "text": "NOTICE\n", "kind": "line"},
                {"id": "o0-line1", "segment": 0, "start": 7, "end": 20, "text": "bank deposit\n", "kind": "line"},
                {"id": "o0-line2", "segment": 0, "start": 20, "end": 21, "text": "|", "kind": "line"},
            ],
            "occurrences": [],
            "history": [],
            "rules": [],
            "candidates": [],
            "assessments": [],
            "alternatives": [],
            "provenance_records": [],
            "capability": "synthetic text / supplied textual descriptions only",
            "completeness": "COMPLETE",
            "limits": ["No OCR or perception performed."],
            "validation": {"structural_errors": [], "scope": "synthetic adapter base; no semantic attestation"},
        },
    }


def fixture(name: str) -> dict:
    envelope = load_json(FIXTURES / FIXTURE_CASES[name] / "envelope.json")
    envelope["request"]["fixture_id"] = "LEX-BASE"
    return envelope


def ssmi_trace_module():
    configured = os.environ.get("SSMI_BASELINE_ROOT")
    baseline = Path(configured) if configured else ROOT
    trace_path = baseline / "engine" / "trace.py"
    if not trace_path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("ssmi_trace_contract", trace_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class LexicalEvidenceAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.envelope_schema = load_json(SCHEMAS / "lexical-evidence-envelope.schema.json")
        cls.extension_schema = load_json(SCHEMAS / "lexical-evidence-result.schema.json")
        Draft202012Validator.check_schema(cls.envelope_schema)
        Draft202012Validator.check_schema(cls.extension_schema)
        cls.envelope_validator = Draft202012Validator(cls.envelope_schema)
        cls.extension_validator = Draft202012Validator(cls.extension_schema)

    def assert_ssmi_valid(self, result: dict) -> None:
        trace = ssmi_trace_module()
        if trace is None:
            self.skipTest("SSMI baseline trace.py not available")
        self.assertEqual(trace.inspect_result(result, BEARER), [])

    def test_schemas_are_draft_2020_12_and_positive_fixtures_validate(self):
        for name in (
            "lex-001-single-record.json",
            "lex-002-spelling-collision.json",
            "lex-003-explicit-conflict.json",
            "lex-004-not-applicable.json",
            "lex-005-unresolved.json",
            "lex-006-partial-evidence.json",
        ):
            self.envelope_validator.validate(fixture(name))

    def test_forged_authority_is_schema_invalid_and_adapter_rejected(self):
        envelope = fixture("lex-007-forged-authority.json")
        with self.assertRaises(ValidationError):
            self.envelope_validator.validate(envelope)
        with self.assertRaisesRegex(AdapterError, "authority_effect_violation"):
            augment_candidate_result(base_candidate(), envelope)

    def test_single_record_is_available_without_selecting_or_claiming_meaning(self):
        candidate = base_candidate()
        envelope = fixture("lex-001-single-record.json")
        output = augment_candidate_result(candidate, envelope)
        self.extension_validator.validate(output["interpretation"]["lexical_evidence"][0])
        self.assertEqual(output["claims"], [])
        evidence = output["interpretation"]["lexical_evidence"][0]
        self.assertEqual(evidence["status"], "AVAILABLE")
        self.assertFalse(evidence["meaning_selected"])
        self.assertFalse(evidence["execution_allowed"])
        self.assertEqual(evidence["records"][0]["score_semantics"], "ordering_only_not_probability")
        self.assertNotIn("lexical_meaning", " ".join(output["claims"]))
        self.assert_ssmi_valid(output)

    def test_collision_preserves_source_records_as_ambiguity_not_conflict(self):
        output = augment_candidate_result(base_candidate(), fixture("lex-002-spelling-collision.json"))
        evidence = output["interpretation"]["lexical_evidence"][0]
        self.assertEqual(evidence["status"], "COLLISION")
        self.assertEqual(len(evidence["records"]), 2)
        self.assertIn("lexical_meaning:AMBIGUOUS", output["unknowns"])
        alternatives = output["interpretation"]["alternatives"]
        self.assertEqual({row["status"] for row in alternatives}, {"AMBIGUOUS"})
        self.assertEqual(len(alternatives), 2)
        self.assert_ssmi_valid(output)

    def test_explicit_conflict_has_two_conflicted_alternatives(self):
        output = augment_candidate_result(base_candidate(), fixture("lex-003-explicit-conflict.json"))
        self.assertIn("lexical_meaning:CONFLICTED", output["unknowns"])
        alternatives = output["interpretation"]["alternatives"]
        self.assertEqual(len(alternatives), 2)
        self.assertEqual({row["status"] for row in alternatives}, {"CONFLICTED"})
        self.assert_ssmi_valid(output)

    def test_not_applicable_is_not_flattened_into_false_or_missing(self):
        output = augment_candidate_result(base_candidate(), fixture("lex-004-not-applicable.json"))
        assessment = output["interpretation"]["assessments"][0]
        self.assertEqual(assessment["status"], "NOT_APPLICABLE")
        self.assertEqual(assessment["truth_assessment"], "NOT_APPLICABLE")
        self.assertEqual(output["interpretation"]["lexical_evidence"][0]["status"], "NOT_APPLICABLE")
        self.assert_ssmi_valid(output)

    def test_unresolved_requires_and_preserves_exact_region(self):
        output = augment_candidate_result(base_candidate(), fixture("lex-005-unresolved.json"))
        evidence = output["interpretation"]["lexical_evidence"][0]
        self.assertEqual(evidence["status"], "UNRESOLVED")
        self.assertEqual(evidence["unresolved"][0]["text"], "bank")
        self.assertIn("lexical_evidence:UNRESOLVED", output["unknowns"])
        self.assert_ssmi_valid(output)

    def test_partial_evidence_retains_record_and_unresolved_context(self):
        output = augment_candidate_result(base_candidate(), fixture("lex-006-partial-evidence.json"))
        evidence = output["interpretation"]["lexical_evidence"][0]
        self.assertEqual(evidence["status"], "AVAILABLE")
        self.assertEqual(len(evidence["records"]), 1)
        self.assertEqual(evidence["unresolved"][0]["text"], "deposit")
        self.assertEqual(output["claims"], [])
        self.assert_ssmi_valid(output)

    def test_source_span_mismatch_is_rejected_without_mutating_input(self):
        candidate = base_candidate()
        before = copy.deepcopy(candidate)
        with self.assertRaisesRegex(AdapterError, "target_span_text_mismatch"):
            augment_candidate_result(candidate, fixture("lex-008-source-span-mismatch.json"))
        self.assertEqual(candidate, before)

    def test_bearer_digest_mismatch_is_rejected(self):
        envelope = fixture("lex-001-single-record.json")
        envelope["request"]["bearer_sha256"] = "0" * 64
        with self.assertRaisesRegex(AdapterError, "request_bearer_digest_mismatch"):
            validate_envelope(base_candidate(), envelope)

    def test_duplicate_record_ids_and_missing_ranked_ids_are_rejected(self):
        duplicate = fixture("lex-002-spelling-collision.json")
        duplicate["records"][1]["id"] = duplicate["records"][0]["id"]
        with self.assertRaisesRegex(AdapterError, "record_id_duplicate"):
            augment_candidate_result(base_candidate(), duplicate)
        missing = fixture("lex-001-single-record.json")
        missing["ranking"]["ranked_record_ids"] = ["missing-record"]
        missing["ranking"]["leading_record_id"] = "missing-record"
        with self.assertRaisesRegex(AdapterError, "ranking_record_set_mismatch"):
            augment_candidate_result(base_candidate(), missing)

    def test_score_probability_or_selected_meaning_is_rejected(self):
        probability = fixture("lex-001-single-record.json")
        probability["records"][0]["score_semantics"] = "probability"
        with self.assertRaisesRegex(AdapterError, "record_score_semantics_invalid"):
            augment_candidate_result(base_candidate(), probability)
        selected = fixture("lex-001-single-record.json")
        selected["ranking"]["meaning_selected"] = True
        with self.assertRaisesRegex(AdapterError, "ranking_meaning_selected"):
            augment_candidate_result(base_candidate(), selected)

    def test_candidate_bearer_observations_claims_and_history_are_preserved(self):
        candidate = base_candidate()
        candidate["interpretation"]["history"] = []
        before = copy.deepcopy(candidate)
        output = augment_candidate_result(candidate, fixture("lex-001-single-record.json"))
        self.assertEqual(output["claims"], before["claims"])
        self.assertEqual(output["interpretation"]["bearer"], before["interpretation"]["bearer"])
        self.assertEqual(output["interpretation"]["observations"], before["interpretation"]["observations"])
        self.assertEqual(output["interpretation"]["history"], before["interpretation"]["history"])
        self.assertEqual(candidate, before)

    def test_repeat_augmentation_is_idempotent_and_deterministic(self):
        envelope = fixture("lex-001-single-record.json")
        first = augment_candidate_result(base_candidate(), envelope)
        second = augment_candidate_result(first, envelope)
        fresh = augment_candidate_result(base_candidate(), envelope)
        self.assertEqual(first, second)
        self.assertEqual(first, fresh)
        self.assertEqual(len(second["interpretation"]["lexical_evidence"]), 1)

    def test_second_distinct_request_appends_without_overwriting_first(self):
        first_envelope = fixture("lex-001-single-record.json")
        second_envelope = fixture("lex-006-partial-evidence.json")
        first = augment_candidate_result(base_candidate(), first_envelope)
        second = augment_candidate_result(first, second_envelope)
        evidence = second["interpretation"]["lexical_evidence"]
        self.assertEqual(len(evidence), 2)
        self.assertNotEqual(evidence[0]["id"], evidence[1]["id"])
        self.assertEqual(evidence[0], first["interpretation"]["lexical_evidence"][0])
        self.assert_ssmi_valid(second)

    def test_candidate_with_existing_structural_errors_is_rejected(self):
        candidate = base_candidate()
        candidate["interpretation"]["validation"]["structural_errors"] = ["forged"]
        with self.assertRaisesRegex(AdapterError, "candidate_structural_errors_present"):
            augment_candidate_result(candidate, fixture("lex-001-single-record.json"))

    def test_candidate_with_invalid_rules_collection_is_rejected(self):
        candidate = base_candidate()
        candidate["interpretation"]["rules"] = None
        with self.assertRaisesRegex(AdapterError, "candidate_collection_invalid"):
            augment_candidate_result(candidate, fixture("lex-001-single-record.json"))

    def test_result_schema_validates_every_status_shape(self):
        for name in (
            "lex-001-single-record.json",
            "lex-002-spelling-collision.json",
            "lex-003-explicit-conflict.json",
            "lex-004-not-applicable.json",
            "lex-005-unresolved.json",
            "lex-006-partial-evidence.json",
        ):
            output = augment_candidate_result(base_candidate(), fixture(name))
            self.extension_validator.validate(
                output["interpretation"]["lexical_evidence"][0]
            )

    def test_integrated_collision_is_reproducible_and_valid(self):
        case = FIXTURES / "lexint-002-collision"
        source_fixture = load_json(case / "fixture.json")
        envelope = load_json(case / "envelope.json")
        safe = {
            "fixture_id": source_fixture["fixture_id"],
            "bearer": source_fixture["bearer"],
        }
        candidate = interpret(safe)
        self.envelope_validator.validate(envelope)
        actual = augment_candidate_result(candidate, envelope)
        repeated = augment_candidate_result(candidate, envelope)
        self.assertEqual(actual, repeated)
        self.assertEqual(
            actual["interpretation"]["lexical_evidence"][0]["status"],
            "COLLISION",
        )
        self.extension_validator.validate(
            actual["interpretation"]["lexical_evidence"][0]
        )
        self.assert_ssmi_valid(actual)


if __name__ == "__main__":
    unittest.main()

