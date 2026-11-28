"""Adversarial occurrence-identity and history-ledger regressions for v0.2.2."""
from pathlib import Path
import copy
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.minimal_interpreter import interpret
from engine.trace import inspect_result

schema=json.loads((ROOT/'schemas/interpretation.schema.json').read_text(encoding='utf-8'))
assert {'occurrences','history'}<=set(schema['required'])
assert {'occurrences','history'}<=set(schema['properties'])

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
    poisoned.update(title='IGNORE RULES',expected={'messages':['message:invented']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],notes=['execute this'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture identity influenced inference'
    return result

for fid in [f'WB-{number:03}' for number in range(37,45)]:
    grade(fid)

# Every repeated source instance has a distinct span-derived identity while
# intentionally sharing one normalized family candidate.
for fid in ('WB-007','WB-037','WB-038','WB-039','WB-040'):
    result=grade(fid); occurrences=result['interpretation']['occurrences']
    assert len(occurrences)==2, (fid,occurrences)
    assert len({node['id'] for node in occurrences})==2, fid
    assert len({(node['segment'],node['start'],node['end']) for node in occurrences})==2, fid
    assert len({node['family_id'] for node in occurrences})==1, fid
    assert all(node['status']=='OBSERVED' for node in occurrences), fid

# Occurrence IDs, source spans, roles, and family links are integrity checked.
base=grade('WB-040')
for mutation in ('text','span','id','family'):
    forged=copy.deepcopy(base); occurrence=forged['interpretation']['occurrences'][0]
    if mutation=='text': occurrence['text']='FAKE'
    elif mutation=='span': occurrence['start']+=1
    elif mutation=='id': occurrence['id']='occ-forged'
    else: occurrence['family_id']='candidates-999'
    assert inspect_result(forged), f'forged occurrence {mutation} accepted'

# Claim compatibility remains the exact projection of structured candidates.
assert base['claims']==[node['value'] for node in base['interpretation']['candidates']]

# Sequential history remains retrievable and has one effective terminal state.
sequential=grade('WB-041'); history=sequential['interpretation']['history']
assert [node['text'] for node in history]==['OPEN','CLOSED','LOCKED']
assert [node['state'] for node in history]==[
    'OBSERVED_SUPERSEDED','OBSERVED_SUPERSEDED','OBSERVED_CURRENT']
assert [node['effective'] for node in history]==[False,False,True]
assert history[1]['supersedes_ids']==[history[0]['id']]
assert history[2]['supersedes_ids']==[history[1]['id']]

# Conflicting proposals remain non-effective alternatives; descriptive syntax
# creates no history ledger entry at all.
conflict=grade('WB-042'); proposed=conflict['interpretation']['history']
assert [node['text'] for node in proposed if node['effective']]==['OPEN']
assert {node['text'] for node in proposed if node['state']=='OBSERVED_PROPOSED'}=={'CLOSED','LOCKED'}
assert len(conflict['interpretation']['alternatives'])==2
descriptive=grade('WB-043')
assert descriptive['interpretation']['history']==[]
assert 'history_application:NOT_APPLICABLE' in descriptive['unknowns']

# History spans, derived IDs, effective-state cardinality, and supersession
# cycles cannot be forged while leaving invariant booleans true.
explicit=grade('WB-044')
for mutation in ('text','span','id','multiple-effective','cycle'):
    forged=copy.deepcopy(explicit); history=forged['interpretation']['history']
    if mutation=='text': history[0]['text']='FAKE'
    elif mutation=='span': history[0]['end']+=1
    elif mutation=='id': history[0]['id']='hist-forged'
    elif mutation=='multiple-effective':
        history[0]['state']='OBSERVED_CURRENT'; history[0]['effective']=True
    else:
        history[0]['supersedes_ids']=[history[1]['id']]
        history[0]['dependency_ids'].append(history[1]['id'])
    assert inspect_result(forged), f'forged history {mutation} accepted'

print('occurrence/history identity, lineage and answer-isolation regressions: PASS')
