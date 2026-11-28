"""SSMI LexicalEvidence adapter public interface."""

from .lexical_evidence_adapter import (
    AdapterError,
    CONTRACT_ID,
    augment_candidate_result,
    canonical_digest,
    validate_envelope,
)

__all__ = [
    "AdapterError",
    "CONTRACT_ID",
    "augment_candidate_result",
    "canonical_digest",
    "validate_envelope",
]

