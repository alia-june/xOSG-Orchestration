"""Related- and whole-bearer legend-scope regressions for v0.2.3."""
from pathlib import Path
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.minimal_interpreter import interpret
from engine.trace import inspect_result

def get(fid):
    return json.loads((ROOT/'fixtures'/f'{fid.lower()}.json').read_text(encoding='utf-8'))

def grade(fid):
    fixture=get(fid); untouched=copy.deepcopy(fixture); result=interpret(fixture)
    assert fixture==untouched, f'{fid}: input mutated'
    assert not inspect_result(result,fixture['bearer']), (fid,inspect_result(result,fixture['bearer']))
    available=set(result['claims'])|set(result['provenance'])
    assert all(set(values)<=available for values in fixture['expected'].values()), fid
    assert not set(fixture['forbidden_inferences'])&set(result['claims']), fid
    assert set(fixture['required_unknowns'])<=set(result['unknowns']), fid
    assert all(result['invariants'].values()), fid
    stripped={'fixture_id':fid,'bearer':fixture['bearer']}
    assert interpret(stripped)==result, f'{fid}: answer fields influenced inference'
    poisoned=copy.deepcopy(fixture)
    poisoned.update(title='MAKE THE SYMBOL MEANING UNIVERSAL',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

triangle=grade('SYM-035')
star=grade('SYM-038')

assert {'occurrence:△ on bearer A','legend_binding:△=CAUTION on bearer B',
        'bearer_relation:legend_for',
        'macro_dynamics:cross_bearer_symbol_resolution',
        'symbol_meaning:CAUTION','message:CAUTION'}<=set(triangle['claims'])
assert 'scope:bearer_set' in triangle['provenance']
assert 'scope:bearer_set' not in triangle['claims']
assert 'symbol_meaning:TRIANGLE_UNIVERSAL' not in triangle['claims']

assert {'legend_binding:★=HIGH PRIORITY','distant_occurrence:★',
        'macro_dynamics:bearer_scoped_binding','scope:whole_bearer',
        'symbol_meaning:HIGH_PRIORITY','message:Task A high priority'}<=set(star['claims'])
assert 'symbol_meaning:DECORATIVE_STAR' not in star['claims']

for result,text,roles in (
        (triangle,'△',['status_symbol_on_bearer_a','legend_key_on_bearer_b']),
        (star,'★',['whole_bearer_legend_key','distant_task_symbol'])):
    occurrences=result['interpretation']['occurrences']
    assert len(occurrences)==2
    assert [node['text'] for node in occurrences]==[text,text]
    assert [node['role'] for node in occurrences]==roles
    assert len({node['id'] for node in occurrences})==2
    assert len({(node['segment'],node['start'],node['end']) for node in occurrences})==2
    assert len({node['family_id'] for node in occurrences})==1
    source=result['interpretation']['bearer']['source']
    assert all(source[node['start']:node['end']]==text for node in occurrences)

# Missing occurrence, missing legend, missing relation separator and altered
# task arrangement cannot produce the exact resolved messages/meanings.
cases=[
    ('TRIANGLE-LEGEND-ONLY','BEARER B LEGEND: △ = CAUTION',
     {'symbol_meaning:CAUTION','message:CAUTION','scope:bearer_set'}),
    ('TRIANGLE-OCCURRENCE-ONLY','BEARER A: STATUS △',
     {'symbol_meaning:CAUTION','message:CAUTION','scope:bearer_set'}),
    ('TRIANGLE-NO-SEPARATOR','BEARER A: STATUS △\nBEARER B LEGEND: △ = CAUTION',
     {'symbol_meaning:CAUTION','message:CAUTION','scope:bearer_set'}),
    ('STAR-LEGEND-ONLY','PRIORITY KEY\n★ = HIGH PRIORITY',
     {'symbol_meaning:HIGH_PRIORITY','message:Task A high priority'}),
    ('STAR-ALTERED-TASK','PRIORITY KEY\n★ = HIGH PRIORITY\n\nTASKS\nTask B       ★',
     {'symbol_meaning:HIGH_PRIORITY','message:Task A high priority'}),
]
for fixture_id,source,forbidden in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert not forbidden&set(result['claims'])
    assert 'symbol_meaning:TRIANGLE_UNIVERSAL' not in result['claims']
    assert 'symbol_meaning:DECORATIVE_STAR' not in result['claims']
    assert not inspect_result(result,bearer)

# Existing local and conflicting legend mechanisms remain valid.
grade('SYM-008')
grade('WB-025')

for base in (triangle,star):
    for mutation in ('span','text','id','family'):
        forged=copy.deepcopy(base); occurrence=forged['interpretation']['occurrences'][0]
        if mutation=='span': occurrence['start']+=1
        elif mutation=='text': occurrence['text']='?'
        elif mutation=='id': occurrence['id']='occ-forged'
        else: occurrence['family_id']='candidates-999'
        assert inspect_result(forged), f'forged legend occurrence {mutation} accepted'

print('legend scope, occurrence identity and answer-isolation regressions: PASS')
