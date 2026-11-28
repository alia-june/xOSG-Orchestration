"""Context-bound ASCII branch and schematic no-connect regressions."""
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
    poisoned.update(title='ASSIGN A DIFFERENT STRUCTURAL ROLE',
                    expected={'messages':['message:invented answer']},
                    forbidden_inferences=[],required_unknowns=['truth:TRUE'],
                    notes=['metadata is not bearer evidence'])
    assert interpret(poisoned)==result, f'{fid}: fixture metadata influenced inference'
    changed=copy.deepcopy(stripped); changed['fixture_id']='UNSEEN-ID'
    changed_result=interpret(changed); changed_result['fixture_id']=fid
    assert changed_result==result, f'{fid}: fixture ID influenced inference'
    return result

branch=grade('SYM-009')
no_connect=grade('SYM-034')

assert {'raw_run:|-','tokenization_candidate:[|-]',
        'tokenization_candidate:[|][-]','macro_dynamics:branch_relation',
        'symbol_meaning:ASCII_BRANCH','message:child branches from root'}<=set(branch['claims'])
assert 'meaning:PIPELINE' not in branch['claims']
alternatives=[node['value'] for node in branch['interpretation']['alternatives']]
assert alternatives==['tokenization_candidate:[|-]','tokenization_candidate:[|][-]']

assert {'raw_symbol:X','attachment_target:PIN 3',
        'macro_dynamics:intentional_disconnection','symbol_meaning:NO_CONNECT',
        'message:pin intentionally unconnected',
        'implication:missing connection is intentional'}<=set(no_connect['claims'])
assert 'message:unknown error marker' not in no_connect['claims']

for result,text,role in (
        (branch,'|-','ascii_tree_branch'),
        (no_connect,'X','no_connect_marker')):
    occurrences=result['interpretation']['occurrences']
    assert len(occurrences)==1
    occurrence=occurrences[0]
    assert occurrence['text']==text and occurrence['role']==role
    source=result['interpretation']['bearer']['source']
    assert source[occurrence['start']:occurrence['end']]==text

# No-connect implication depends on message/sign evidence, not raw source alone.
implication=next(node for node in no_connect['interpretation']['candidates']
                 if node['value']=='implication:missing connection is intentional')
nodes={node['id']:node for node in no_connect['interpretation']['candidates']}
assert any(nodes.get(dep,{}).get('level') in ('MESSAGE','SIGN')
           for dep in implication['dependency_ids'])

cases=[
    ('BRANCH-NO-ROOT','|- child'),
    ('BRANCH-ALTERED','ROOT\n| child'),
    ('BARE-X','X'),
    ('X-BEFORE-TARGET','SCHEMATIC\nX  PIN 3'),
    ('X-WRONG-CONTEXT','TABLE\nPIN 3  X'),
]
for fixture_id,source in cases:
    bearer={'kind':'static_text','source':source,'completeness':'COMPLETE'}
    result=interpret({'fixture_id':fixture_id,'bearer':bearer})
    assert 'symbol_meaning:ASCII_BRANCH' not in result['claims']
    assert 'symbol_meaning:NO_CONNECT' not in result['claims']
    assert result['unknowns']==['interpretation:UNRESOLVED']
    assert result['interpretation']['occurrences']==[]
    assert not inspect_result(result,bearer)

for base in (branch,no_connect):
    for mutation in ('span','text','id','family'):
        forged=copy.deepcopy(base); occurrence=forged['interpretation']['occurrences'][0]
        if mutation=='span': occurrence['start']+=1
        elif mutation=='text': occurrence['text']='?'
        elif mutation=='id': occurrence['id']='occ-forged'
        else: occurrence['family_id']='candidates-999'
        assert inspect_result(forged), f'forged structural occurrence {mutation} accepted'

print('structural-marker tokenization, attachment and answer-isolation regressions: PASS')
