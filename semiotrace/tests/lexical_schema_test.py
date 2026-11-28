"""Draft 2020-12 schemas cover envelopes and integrated CandidateResults."""
from pathlib import Path
import json
import sys

from jsonschema import Draft202012Validator,ValidationError
from referencing import Registry,Resource

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from engine.minimal_interpreter import attach_lexical_evidence,interpret

SCHEMAS=ROOT/'schemas'
CASES=ROOT/'integration-fixtures'
BASE_URI=SCHEMAS.resolve().as_uri()+'/'

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

candidate_schema=load(SCHEMAS/'candidate-result.schema.json')
interpretation_schema=load(SCHEMAS/'interpretation.schema.json')
envelope_schema=load(SCHEMAS/'lexical-evidence-envelope.schema.json')
result_schema=load(SCHEMAS/'lexical-evidence-result.schema.json')

# Supply file identities in memory so the existing relative schema references
# resolve exactly as they do in the distribution directory.
candidate_schema['$id']=BASE_URI+'candidate-result.schema.json'
interpretation_schema['$id']=BASE_URI+'interpretation.schema.json'
result_schema['$id']=BASE_URI+'lexical-evidence-result.schema.json'
for schema in (candidate_schema,interpretation_schema,envelope_schema,result_schema):
    Draft202012Validator.check_schema(schema)
registry=Registry()
for name,schema in (
        ('candidate-result.schema.json',candidate_schema),
        ('interpretation.schema.json',interpretation_schema),
        ('lexical-evidence-result.schema.json',result_schema)):
    registry=registry.with_resource(BASE_URI+name,Resource.from_contents(schema))
candidate_validator=Draft202012Validator(candidate_schema,registry=registry)
envelope_validator=Draft202012Validator(envelope_schema)
result_validator=Draft202012Validator(result_schema)

positive=[
    'lexint-001-single-record','lexint-002-collision',
    'lexint-003-explicit-conflict','lexint-004-not-applicable',
    'lexint-005-unresolved','lexint-006-partial-evidence',
]
for name in positive:
    case=CASES/name
    fixture=load(case/'fixture.json')
    envelope=load(case/'envelope.json')
    assert not ({'expected','forbidden_inferences','required_unknowns'} & set(fixture))
    envelope_validator.validate(envelope)
    base=interpret({'fixture_id':fixture['fixture_id'],'bearer':fixture['bearer']})
    result=attach_lexical_evidence(base,[envelope])
    result_validator.validate(result['interpretation']['lexical_evidence'][0])
    candidate_validator.validate(result)

forged=load(CASES/'lexint-007-forged-authority'/'envelope.json')
try:
    envelope_validator.validate(forged)
except ValidationError:
    pass
else:
    raise AssertionError('forged authority passed the envelope schema')

# Source-span mismatch is intentionally schema-valid: its error is a
# cross-document relationship that only the runtime can establish.
span_mismatch=load(CASES/'lexint-008-source-span-mismatch'/'envelope.json')
envelope_validator.validate(span_mismatch)

print('lexical envelope, result and CandidateResult schema integration: PASS')
