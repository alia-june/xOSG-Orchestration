"""Explicit-ambiguity retention and deterministic loose/fuzzy regressions."""
from pathlib import Path
import copy
import json
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from engine.minimal_interpreter import interpret
from engine.trace import inspect_result
from runner.loose_fuzzy_campaign import (
    EXPANDED_FIXTURE_SCOPE,ORIGINAL_FIXTURE_SCOPE,campaign_declaration,
    run_campaign,write_campaign,
)
from runner.run_validation import validate_candidate_structure


def load_fixture(fixture_id):
    path=ROOT/'fixtures'/f'{fixture_id.lower()}.json'
    return json.loads(path.read_text(encoding='utf-8'))


def assert_rejected(candidate,label):
    errors=inspect_result(candidate)
    assert 'explicit ambiguity alternative missing or duplicated' in errors,(label,errors)
    assert validate_candidate_structure(candidate),f'{label} accepted structurally'


# The known bases retain one AMBIGUOUS structured alternative for every
# explicitly enumerated tokenization or reading-order candidate.
for fixture_id in ('SYM-012','SYM-017','WB-010'):
    base=interpret(load_fixture(fixture_id))
    assert not inspect_result(base),(fixture_id,inspect_result(base))
    assert not validate_candidate_structure(base),fixture_id

    alternatives=base['interpretation']['alternatives']
    target=alternatives[0]

    missing_one=copy.deepcopy(base)
    missing_one['interpretation']['alternatives'].pop(0)
    assert_rejected(missing_one,f'{fixture_id}: one alternative removed')

    missing_all=copy.deepcopy(base)
    missing_all['interpretation']['alternatives']=[]
    assert_rejected(missing_all,f'{fixture_id}: all alternatives removed')

    wrong_value=copy.deepcopy(base)
    wrong_value['interpretation']['alternatives'][0]['value']=target['value']+':forged'
    assert_rejected(wrong_value,f'{fixture_id}: alternative value changed')

    wrong_rule=copy.deepcopy(base)
    wrong_rule['interpretation']['alternatives'][0]['rule_id']='forged-rule'
    assert_rejected(wrong_rule,f'{fixture_id}: alternative rule changed')

    wrong_status=copy.deepcopy(base)
    wrong_status['interpretation']['alternatives'][0]['status']='CANDIDATE'
    assert_rejected(wrong_status,f'{fixture_id}: alternative status changed')

    duplicated=copy.deepcopy(base)
    duplicate=copy.deepcopy(duplicated['interpretation']['alternatives'][0])
    duplicate['id']='alternatives-duplicate'
    duplicated['interpretation']['alternatives'].append(duplicate)
    assert_rejected(duplicated,f'{fixture_id}: alternative duplicated')

# General ambiguity remains valid when a rule does not explicitly enumerate
# alternatives; the correction is deliberately narrower than all AMBIGUOUS or
# UNRESOLVED assessments.
general_ambiguity=interpret(load_fixture('SYM-001'))
assert general_ambiguity['interpretation']['alternatives']==[]
assert any(node['status']=='AMBIGUOUS'
           for node in general_ambiguity['interpretation']['assessments'])
assert not inspect_result(general_ambiguity),inspect_result(general_ambiguity)
assert not validate_candidate_structure(general_ambiguity)

# Two independent runs must produce identical replay artifacts and no retained
# failure cases. This locks the seed, 1,492-row ceiling and expected outcomes.
original_declaration=campaign_declaration()
expanded_declaration=campaign_declaration(include_nfx=True)
assert original_declaration=={
    'campaign_version':'1.1',
    'fixture_scope':ORIGINAL_FIXTURE_SCOPE,
    'fixture_count':82,
    'excluded_fixture_prefixes':['NFX-'],
    'declared_rows':1492,
}
assert expanded_declaration=={
    'campaign_version':'1.1',
    'fixture_scope':EXPANDED_FIXTURE_SCOPE,
    'fixture_count':94,
    'excluded_fixture_prefixes':[],
    'declared_rows':1708,
}
assert expanded_declaration['declared_rows']-original_declaration['declared_rows']==216

with tempfile.TemporaryDirectory() as first_dir,tempfile.TemporaryDirectory() as second_dir:
    rows_a,summary_a,retained_a=run_campaign()
    rows_b,summary_b,retained_b=run_campaign()
    paths_a=write_campaign(rows_a,summary_a,retained_a,first_dir)
    paths_b=write_campaign(rows_b,summary_b,retained_b,second_dir)

    assert summary_a==summary_b
    assert summary_a['status']=='PASS'
    assert summary_a['campaign_version']=='1.1'
    assert summary_a['fixture_scope']==ORIGINAL_FIXTURE_SCOPE
    assert summary_a['fixture_count']==82
    assert summary_a['excluded_fixture_prefixes']==['NFX-']
    assert summary_a['total_rows']==1492
    assert summary_a['executed_cases']==1388
    assert summary_a['not_applicable_cases']==104
    assert summary_a['false_acceptances']==0
    assert summary_a['false_rejections']==0
    assert not any(row['fixture_id'].startswith('NFX-') for row in rows_a)
    assert not retained_a and not retained_b
    assert paths_a[2] is None and paths_b[2] is None
    assert paths_a[0].read_bytes()==paths_b[0].read_bytes()
    assert paths_a[1].read_bytes()==paths_b[1].read_bytes()
    assert paths_a[0].read_bytes()==(ROOT/'validation'/'loose-fuzzy-cases.jsonl').read_bytes()
    assert paths_a[1].read_bytes()==(ROOT/'validation'/'loose-fuzzy-summary.json').read_bytes()

print('explicit ambiguity retention and deterministic 82-fixture loose/fuzzy campaign: PASS')
