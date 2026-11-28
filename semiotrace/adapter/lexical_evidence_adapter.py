"""Attach source-separated lexical evidence to an SSMI CandidateResult.

This adapter is deliberately transport-only.  It verifies the relationship
between an existing preserved bearer and a caller-supplied lexical-evidence
envelope, then adds provenance and uncertainty records without selecting a
meaning, asserting a lexical definition, or authorizing execution.
"""

from __future__ import annotations

import copy
from hashlib import sha256
import json
from typing import Any, Mapping


CONTRACT_ID = "ssmi.lexical-evidence/0.1"
ALLOWED_INPUT_STATUSES = frozenset(
    {"records_available", "collision", "conflict", "not_applicable", "unresolved"}
)
ALLOWED_TARGET_KINDS = frozenset({"word", "non_lexical_symbol"})
ALLOWED_ORIGIN_CLASSES = frozenset(
    {
        "DETERMINISTIC_RULE",
        "STATISTICAL_MODEL",
        "LLM_INFERENCE",
        "EXTERNAL_LOOKUP",
        "ADAPTER_NORMALIZATION",
    }
)
ALLOWED_REFERENCE_KINDS = frozenset({"source_native", "generated_local_locator"})
SCORE_SEMANTICS = "ordering_only_not_probability"
HEX = frozenset("0123456789abcdef")


class AdapterError(ValueError):
    """A deterministic contract violation that prevents augmentation."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        message = code if not detail else f"{code}: {detail}"
        super().__init__(message)


def _canonical_bytes(value: object) -> bytes:
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as error:
        raise AdapterError("non_canonical_json", str(error)) from error


def canonical_digest(value: object) -> str:
    """Return the canonical SHA-256 used for bearer and envelope identity."""

    return sha256(_canonical_bytes(value)).hexdigest()


def _require(condition: bool, code: str, detail: str = "") -> None:
    if not condition:
        raise AdapterError(code, detail)


def _is_digest(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


def _require_string(value: object, code: str) -> str:
    _require(isinstance(value, str) and bool(value), code)
    return value


def _segments(graph: Mapping[str, Any]) -> list[str]:
    bearer = graph.get("bearer")
    _require(isinstance(bearer, Mapping), "candidate_bearer_missing")
    source = bearer.get("source")
    values = source if isinstance(source, list) else [source]
    _require(bool(values) and all(isinstance(value, str) for value in values), "candidate_bearer_invalid")
    return list(values)


def _node_ids(graph: Mapping[str, Any]) -> set[str]:
    collections = (
        "observations",
        "occurrences",
        "history",
        "candidates",
        "assessments",
        "alternatives",
        "provenance_records",
    )
    identifiers: list[str] = []
    for name in collections:
        rows = graph.get(name)
        _require(isinstance(rows, list), "candidate_collection_invalid", name)
        for row in rows:
            _require(isinstance(row, Mapping), "candidate_node_invalid", name)
            identifier = row.get("id")
            _require(isinstance(identifier, str) and bool(identifier), "candidate_node_id_missing", name)
            identifiers.append(identifier)
    _require(len(identifiers) == len(set(identifiers)), "candidate_node_id_duplicate")
    return set(identifiers)


def _validate_projection(candidate: Mapping[str, Any], graph: Mapping[str, Any]) -> None:
    for field, collection in (
        ("claims", "candidates"),
        ("unknowns", "assessments"),
        ("provenance", "provenance_records"),
    ):
        flat = candidate.get(field)
        rows = graph.get(collection)
        _require(isinstance(flat, list) and isinstance(rows, list), "candidate_projection_missing", field)
        expected = [row.get("value") for row in rows if isinstance(row, Mapping)]
        _require(flat == expected, "candidate_projection_mismatch", field)


def _validate_candidate_result(candidate: Mapping[str, Any]) -> tuple[Mapping[str, Any], list[str]]:
    _require(isinstance(candidate, Mapping), "candidate_result_not_object")
    fixture_id = _require_string(candidate.get("fixture_id"), "candidate_fixture_id_missing")
    graph = candidate.get("interpretation")
    _require(isinstance(graph, Mapping), "candidate_interpretation_missing")
    rules = graph.get("rules")
    _require(isinstance(rules, list), "candidate_collection_invalid", "rules")
    _require(all(isinstance(rule, Mapping) for rule in rules), "candidate_rule_invalid")
    rule_ids = [rule.get("id") for rule in rules]
    _require(
        all(isinstance(identifier, str) and identifier for identifier in rule_ids),
        "candidate_rule_id_missing",
    )
    _require(len(rule_ids) == len(set(rule_ids)), "candidate_rule_id_duplicate")
    _segments(graph)
    bearer = graph["bearer"]
    bearer_digest = graph.get("bearer_sha256")
    _require(_is_digest(bearer_digest), "candidate_bearer_digest_invalid")
    _require(bearer_digest == canonical_digest(bearer), "candidate_bearer_digest_mismatch")
    _node_ids(graph)
    _validate_projection(candidate, graph)

    invariants = candidate.get("invariants")
    _require(isinstance(invariants, Mapping) and bool(invariants), "candidate_invariants_missing")
    _require(all(value is True for value in invariants.values()), "candidate_invariants_not_satisfied")
    validation = graph.get("validation")
    _require(isinstance(validation, Mapping), "candidate_validation_missing")
    errors = validation.get("structural_errors")
    _require(errors == [], "candidate_structural_errors_present")
    return graph, [fixture_id]


def _validate_target(
    graph: Mapping[str, Any],
    request: Mapping[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    target = request.get("target")
    _require(isinstance(target, Mapping), "target_missing")
    observation_id = _require_string(target.get("observation_id"), "target_observation_id_missing")
    segment = target.get("segment")
    start = target.get("start")
    end = target.get("end")
    text = target.get("text")
    target_kind = target.get("target_kind")
    _require(all(type(value) is int for value in (segment, start, end)), "target_offsets_invalid")
    _require(isinstance(text, str), "target_text_invalid")
    _require(target_kind in ALLOWED_TARGET_KINDS, "target_kind_invalid")

    segments = _segments(graph)
    _require(0 <= segment < len(segments) and 0 <= start <= end <= len(segments[segment]), "target_span_bounds")
    _require(segments[segment][start:end] == text, "target_span_text_mismatch")

    observations = graph.get("observations", [])
    observation = next(
        (row for row in observations if isinstance(row, Mapping) and row.get("id") == observation_id),
        None,
    )
    _require(observation is not None, "target_observation_missing")
    _require(observation.get("segment") == segment, "target_observation_segment_mismatch")
    _require(
        type(observation.get("start")) is int
        and type(observation.get("end")) is int
        and observation["start"] <= start
        and end <= observation["end"],
        "target_not_covered_by_observation",
    )

    context = request.get("context")
    _require(isinstance(context, Mapping), "context_missing")
    _require(context.get("scope") == "whole_bearer", "context_scope_invalid")
    source_ids = context.get("source_ids")
    _require(isinstance(source_ids, list) and bool(source_ids), "context_sources_missing")
    _require(all(isinstance(item, str) and item for item in source_ids), "context_source_id_invalid")
    observation_ids = {row.get("id") for row in observations if isinstance(row, Mapping)}
    _require(set(source_ids) <= observation_ids, "context_source_missing")
    evidence_ids = list(dict.fromkeys([observation_id, *source_ids]))
    return dict(target), evidence_ids


def _validate_provider(provider: object) -> dict[str, Any]:
    _require(isinstance(provider, Mapping), "provider_missing")
    for key in ("module_id", "module_version"):
        _require_string(provider.get(key), f"provider_{key}_missing")
    for key in ("ruleset_digest", "configuration_digest"):
        _require(_is_digest(provider.get(key)), f"provider_{key}_invalid")
    artifact_digest = provider.get("artifact_digest")
    _require(artifact_digest is None or _is_digest(artifact_digest), "provider_artifact_digest_invalid")
    return copy.deepcopy(dict(provider))


def _validate_records(records: object) -> list[dict[str, Any]]:
    _require(isinstance(records, list), "records_not_array")
    output: list[dict[str, Any]] = []
    identifiers: list[str] = []
    for index, raw in enumerate(records):
        _require(isinstance(raw, Mapping), "record_not_object", str(index))
        record = dict(raw)
        identifier = _require_string(record.get("id"), "record_id_missing")
        identifiers.append(identifier)
        for key in (
            "provider",
            "provider_reference",
            "display_spelling",
            "normalized_spelling",
            "part_of_speech",
            "definition",
        ):
            _require_string(record.get(key), f"record_{key}_missing")
        _require(record.get("reference_kind") in ALLOWED_REFERENCE_KINDS, "record_reference_kind_invalid")
        _require(record.get("origin_class") in ALLOWED_ORIGIN_CLASSES, "record_origin_class_invalid")
        source_digest = record.get("source_digest")
        _require(source_digest is None or _is_digest(source_digest), "record_source_digest_invalid")
        score = record.get("score")
        _require(not isinstance(score, bool) and isinstance(score, (int, float)), "record_score_invalid")
        _require(record.get("score_semantics") == SCORE_SEMANTICS, "record_score_semantics_invalid")
        output.append(copy.deepcopy(record))
    _require(len(identifiers) == len(set(identifiers)), "record_id_duplicate")
    return output


def _validate_ranking(ranking: object, records: list[dict[str, Any]]) -> dict[str, Any]:
    _require(isinstance(ranking, Mapping), "ranking_missing")
    result = copy.deepcopy(dict(ranking))
    _require_string(result.get("method_id"), "ranking_method_missing")
    _require(result.get("meaning_selected") is False, "ranking_meaning_selected")
    _require(result.get("score_semantics") == SCORE_SEMANTICS, "ranking_score_semantics_invalid")
    ranked = result.get("ranked_record_ids")
    _require(isinstance(ranked, list) and all(isinstance(item, str) for item in ranked), "ranking_ids_invalid")
    record_ids = [record["id"] for record in records]
    _require(len(ranked) == len(set(ranked)), "ranking_id_duplicate")
    _require(set(ranked) == set(record_ids), "ranking_record_set_mismatch")
    leading = result.get("leading_record_id")
    if record_ids:
        _require(isinstance(leading, str) and leading in ranked, "ranking_leading_record_invalid")
    else:
        _require(leading is None and ranked == [], "ranking_empty_state_invalid")
    return result


def _validate_unresolved(graph: Mapping[str, Any], unresolved: object) -> list[dict[str, Any]]:
    _require(isinstance(unresolved, list), "unresolved_not_array")
    segments = _segments(graph)
    output: list[dict[str, Any]] = []
    for index, raw in enumerate(unresolved):
        _require(isinstance(raw, Mapping), "unresolved_not_object", str(index))
        region = dict(raw)
        segment = region.get("segment")
        start = region.get("start")
        end = region.get("end")
        text = region.get("text")
        _require(all(type(value) is int for value in (segment, start, end)), "unresolved_offsets_invalid")
        _require(isinstance(text, str), "unresolved_text_invalid")
        _require_string(region.get("reason"), "unresolved_reason_missing")
        _require(
            0 <= segment < len(segments) and 0 <= start <= end <= len(segments[segment]),
            "unresolved_span_bounds",
        )
        _require(segments[segment][start:end] == text, "unresolved_span_text_mismatch")
        output.append(copy.deepcopy(region))
    return output


def _validate_authority(authority: object) -> dict[str, Any]:
    _require(isinstance(authority, Mapping), "authority_missing")
    result = copy.deepcopy(dict(authority))
    _require(result.get("authority_effect") == "NONE", "authority_effect_violation")
    _require(result.get("meaning_selected") is False, "authority_meaning_selected")
    _require(result.get("execution_allowed") is False, "authority_execution_allowed")
    return result


def validate_envelope(candidate_result: Mapping[str, Any], envelope: Mapping[str, Any]) -> dict[str, Any]:
    """Validate and normalize an envelope without mutating either input."""

    graph, fixture_values = _validate_candidate_result(candidate_result)
    _require(isinstance(envelope, Mapping), "envelope_not_object")
    _require(envelope.get("contract_id") == CONTRACT_ID, "contract_id_invalid")
    request = envelope.get("request")
    _require(isinstance(request, Mapping), "request_missing")
    _require(request.get("fixture_id") == fixture_values[0], "request_fixture_mismatch")
    bearer_digest = request.get("bearer_sha256")
    _require(_is_digest(bearer_digest), "request_bearer_digest_invalid")
    _require(bearer_digest == graph.get("bearer_sha256"), "request_bearer_digest_mismatch")
    target, evidence_ids = _validate_target(graph, request)

    provider = _validate_provider(envelope.get("provider"))
    status = envelope.get("status")
    _require(status in ALLOWED_INPUT_STATUSES, "status_invalid")
    records = _validate_records(envelope.get("records"))
    ranking = _validate_ranking(envelope.get("ranking"), records)
    unresolved = _validate_unresolved(graph, envelope.get("unresolved"))
    authority = _validate_authority(envelope.get("authority"))

    if status == "records_available":
        _require(len(records) >= 1, "records_available_without_records")
    elif status in {"collision", "conflict"}:
        _require(len(records) >= 2, f"{status}_without_alternatives")
    else:
        _require(records == [], f"{status}_with_records")
    if status == "not_applicable":
        _require(target["target_kind"] == "non_lexical_symbol", "not_applicable_for_lexical_target")
    else:
        _require(target["target_kind"] == "word", "lexical_status_for_non_lexical_target")
    if status == "unresolved":
        _require(bool(unresolved), "unresolved_without_region")

    return {
        "contract_id": CONTRACT_ID,
        "request": copy.deepcopy(dict(request)),
        "provider": provider,
        "status": status,
        "records": records,
        "ranking": ranking,
        "unresolved": unresolved,
        "authority": authority,
        "target": target,
        "evidence_ids": evidence_ids,
    }


def _graph_node(
    identifier: str,
    value: str,
    rule_id: str,
    evidence_ids: list[str],
    completeness: str,
    *,
    status: str = "CANDIDATE",
    truth_assessment: str = "UNKNOWN",
) -> dict[str, Any]:
    return {
        "id": identifier,
        "value": value,
        "level": "ANALYSIS",
        "rule_id": rule_id,
        "scope": "whole_bearer",
        "dependency_ids": list(evidence_ids),
        "completeness": completeness,
        "status": status,
        "truth_assessment": truth_assessment,
    }


def augment_candidate_result(
    candidate_result: Mapping[str, Any],
    envelope: Mapping[str, Any],
) -> dict[str, Any]:
    """Return an augmented deep copy or raise ``AdapterError`` atomically."""

    normalized = validate_envelope(candidate_result, envelope)
    envelope_digest = canonical_digest(envelope)
    evidence_id = f"lex-evidence-{envelope_digest[:16]}"
    output = copy.deepcopy(dict(candidate_result))
    graph = output["interpretation"]
    extension = graph.setdefault("lexical_evidence", [])
    _require(isinstance(extension, list), "lexical_extension_invalid")
    existing = next((item for item in extension if isinstance(item, Mapping) and item.get("id") == evidence_id), None)
    if existing is not None:
        _require(existing.get("envelope_sha256") == envelope_digest, "lexical_evidence_id_collision")
        return output

    rule_id = f"lexical-evidence/{envelope_digest[:16]}"
    _require(not any(rule.get("id") == rule_id for rule in graph["rules"]), "lexical_rule_id_collision")
    completeness = graph.get("completeness", graph["bearer"].get("completeness", "UNKNOWN"))
    evidence_ids = normalized["evidence_ids"]
    graph["rules"].append(
        {
            "id": rule_id,
            "source": "adapter/lexical_evidence_adapter.py",
            "scope": "whole_bearer",
            "evidence_ids": list(evidence_ids),
            "authority": "lexical evidence proposal; no meaning selection or action authority",
            "convention_status": "caller-supplied lexical evidence verified for contract and source span; semantic truth not attested",
        }
    )

    provider = normalized["provider"]
    internal_status = {
        "records_available": "AVAILABLE",
        "collision": "COLLISION",
        "conflict": "CONFLICTED",
        "not_applicable": "NOT_APPLICABLE",
        "unresolved": "UNRESOLVED",
    }[normalized["status"]]
    provenance_values = [
        f"lexical_contract:{CONTRACT_ID}",
        f"lexical_provider:{provider['module_id']}@{provider['module_version']}",
        f"lexical_envelope_sha256:{envelope_digest}",
        f"lexical_ranking:{normalized['ranking']['method_id']}",
        "lexical_score_semantics:ordering_only_not_probability",
        "lexical_authority:NONE",
        f"lexical_status:{internal_status}",
    ]
    for index, value in enumerate(provenance_values, start=1):
        node = _graph_node(
            f"lex-prov-{envelope_digest[:12]}-{index}",
            value,
            rule_id,
            evidence_ids,
            completeness,
        )
        graph["provenance_records"].append(node)
        output["provenance"].append(value)

    if normalized["status"] == "collision":
        assessment_value = "lexical_meaning:AMBIGUOUS"
        assessment_status = "AMBIGUOUS"
        truth = "UNKNOWN"
    elif normalized["status"] == "conflict":
        assessment_value = "lexical_meaning:CONFLICTED"
        assessment_status = "CONFLICTED"
        truth = "UNKNOWN"
    elif normalized["status"] == "not_applicable":
        assessment_value = "lexical_analysis:NOT_APPLICABLE"
        assessment_status = "NOT_APPLICABLE"
        truth = "NOT_APPLICABLE"
    elif normalized["status"] == "unresolved":
        assessment_value = "lexical_evidence:UNRESOLVED"
        assessment_status = "UNRESOLVED"
        truth = "UNKNOWN"
    else:
        assessment_value = None
        assessment_status = None
        truth = None

    if assessment_value is not None:
        assessment = _graph_node(
            f"lex-assess-{envelope_digest[:12]}",
            assessment_value,
            rule_id,
            evidence_ids,
            completeness,
            status=assessment_status,
            truth_assessment=truth,
        )
        assessment["dimension"] = assessment_value.rsplit(":", 1)[0]
        graph["assessments"].append(assessment)
        output["unknowns"].append(assessment_value)

    if normalized["status"] in {"collision", "conflict"}:
        alternative_status = "CONFLICTED" if normalized["status"] == "conflict" else "AMBIGUOUS"
        for index, record in enumerate(normalized["records"], start=1):
            value = f"lexical_candidate:{record['provider']}:{record['provider_reference']}"
            graph["alternatives"].append(
                _graph_node(
                    f"lex-alt-{envelope_digest[:12]}-{index}",
                    value,
                    rule_id,
                    evidence_ids,
                    completeness,
                    status=alternative_status,
                )
            )

    extension.append(
        {
            "id": evidence_id,
            "contract_id": CONTRACT_ID,
            "envelope_sha256": envelope_digest,
            "target_observation_id": normalized["target"]["observation_id"],
            "segment": normalized["target"]["segment"],
            "start": normalized["target"]["start"],
            "end": normalized["target"]["end"],
            "observed_text": normalized["target"]["text"],
            "target_kind": normalized["target"]["target_kind"],
            "status": internal_status,
            "provider": normalized["provider"],
            "records": normalized["records"],
            "ranking": normalized["ranking"],
            "unresolved": normalized["unresolved"],
            "authority": normalized["authority"],
            "authority_effect": "NONE",
            "meaning_selected": False,
            "execution_allowed": False,
        }
    )
    graph["validation"]["lexical_evidence_adapter"] = {
        "contract_id": CONTRACT_ID,
        "envelope_sha256": envelope_digest,
        "status": "VALIDATED",
        "scope": "identity, source span, provenance, uncertainty and authority boundaries; no lexical truth attestation",
    }
    return output

