#!/usr/bin/env python3
"""Deterministic finite-matrix exhaustion campaign for the synthetic harness."""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import copy
import hashlib
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))

from engine.minimal_interpreter import interpret
from runner.run_validation import (
    EXPECTED_CLAIM_FIELD_ORDER,INVARIANT_REQUIRED,
    evaluate_candidate_against_fixture,validate_candidate_structure,
    validate_fixture_structure,
)

FIXTURES=ROOT/'fixtures'
RUNNER=ROOT/'runner'/'run_validation.py'
DEFAULT_OUTPUT=ROOT/'validation'
CASE_CEILING=12_000
MATRIX_VERSION='1.1'
ORIGINAL_FIXTURE_SCOPE='immutable_original_corpus'
EXPANDED_FIXTURE_SCOPE='cumulative_corpus_including_nfx'
EXCLUDED_FIXTURE_PREFIXES=('NFX-',)
PLACEMENTS=(
    (),('claims',),('unknowns',),('provenance',),
    ('claims','unknowns'),('claims','provenance'),
    ('unknowns','provenance'),('claims','unknowns','provenance'),
)
INVARIANT_STATES=('true','false','missing','non_boolean')


def canonical_bytes(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,
                      separators=(',',':')).encode('utf-8')


def sha256(value):
    return hashlib.sha256(value).hexdigest()


def flat_candidate(result):
    return {key:copy.deepcopy(result[key]) for key in
            ('fixture_id','claims','unknowns','provenance','invariants')}


def load_fixture_documents(fixtures_dir=FIXTURES,include_nfx=False):
    result=[]
    for path in sorted(Path(fixtures_dir).glob('*.json')):
        fixture=json.loads(path.read_text(encoding='utf-8'))
        fixture_id=fixture.get('fixture_id')
        if (not include_nfx and isinstance(fixture_id,str)
                and fixture_id.startswith(EXCLUDED_FIXTURE_PREFIXES)):
            continue
        result.append(fixture)
    return result


def load_bases(fixtures_dir=FIXTURES,include_nfx=False):
    result=[]
    for fixture in load_fixture_documents(fixtures_dir,include_nfx):
        structured=interpret(fixture)
        result.append((fixture,structured,flat_candidate(structured)))
    return result


def spec(case_id,domain,kind,payload,expected_code,fixture=None,description=''):
    return {
        'case_id':case_id,'domain':domain,'kind':kind,'payload':payload,
        'fixture':fixture,'expected_code':expected_code,
        'description':description,
    }


def candidate_shape_specs(base_flat,base_structured):
    yield spec('EX-CAND-PRESENCE-baseline','candidate_required_presence',
               'candidate_structure',copy.deepcopy(base_flat),0)
    for field in sorted(('fixture_id','claims','unknowns','provenance','invariants')):
        mutated=copy.deepcopy(base_flat); mutated.pop(field)
        yield spec(f'EX-CAND-PRESENCE-missing-{field}',
                   'candidate_required_presence','candidate_structure',mutated,2)

    fixture_id_values=(
        ('valid','WB-001',0),('empty','',2),('lowercase','wb-001',2),
        ('number',1,2),('boolean',True,2),('null',None,2),
        ('array',[],2),('object',{},2),
    )
    for label,value,expected in fixture_id_values:
        mutated=copy.deepcopy(base_flat); mutated['fixture_id']=value
        yield spec(f'EX-CAND-TYPE-fixture_id-{label}','candidate_field_types',
                   'candidate_structure',mutated,expected)

    array_values=(
        ('empty_array',[],0),('string_array',['x'],0),
        ('mixed_array',['x',1],2),('string','x',2),('number',1,2),
        ('boolean',True,2),('null',None,2),('object',{},2),
    )
    for field in ('claims','unknowns','provenance'):
        for label,value,expected in array_values:
            mutated=copy.deepcopy(base_flat); mutated[field]=copy.deepcopy(value)
            yield spec(f'EX-CAND-TYPE-{field}-{label}','candidate_field_types',
                       'candidate_structure',mutated,expected)

    valid_invariants={name:True for name in INVARIANT_REQUIRED}
    invariant_values=(
        ('valid',valid_invariants,0),
        ('valid_extension',{**valid_invariants,'extension':False},0),
        ('empty_object',{},2),('array',[],2),('string','x',2),
        ('number',1,2),('boolean',True,2),('null',None,2),
    )
    for label,value,expected in invariant_values:
        mutated=copy.deepcopy(base_flat); mutated['invariants']=copy.deepcopy(value)
        yield spec(f'EX-CAND-TYPE-invariants-{label}','candidate_field_types',
                   'candidate_structure',mutated,expected)

    valid_with_graph=copy.deepcopy(base_flat)
    valid_with_graph['interpretation']=copy.deepcopy(base_structured['interpretation'])
    interpretation_values=(
        ('valid',valid_with_graph['interpretation'],0),('empty_object',{},2),
        ('array',[],2),('string','x',2),('number',1,2),
        ('boolean',True,2),('null',None,2),
    )
    for label,value,expected in interpretation_values:
        mutated=copy.deepcopy(base_flat); mutated['interpretation']=copy.deepcopy(value)
        yield spec(f'EX-CAND-TYPE-interpretation-{label}',
                   'candidate_optional_field_types','candidate_structure',mutated,expected)


def fixture_shape_specs(base_fixture):
    yield spec('EX-FIX-PRESENCE-baseline','fixture_required_presence',
               'fixture_structure',copy.deepcopy(base_fixture),0)
    for field in sorted(('fixture_id','bearer','expected','forbidden_inferences',
                         'required_unknowns','properties')):
        mutated=copy.deepcopy(base_fixture); mutated.pop(field)
        yield spec(f'EX-FIX-PRESENCE-missing-{field}',
                   'fixture_required_presence','fixture_structure',mutated,2)

    fixture_id_values=(
        ('valid','WB-001',0),('empty','',2),('lowercase','wb-001',2),
        ('number',1,2),('boolean',True,2),('null',None,2),
        ('array',[],2),('object',{},2),
    )
    for label,value,expected in fixture_id_values:
        mutated=copy.deepcopy(base_fixture); mutated['fixture_id']=value
        yield spec(f'EX-FIX-TYPE-fixture_id-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    object_values=(('valid',base_fixture['bearer'],0),('empty_object',{},2),
                   ('array',[],2),('string','x',2),('number',1,2),
                   ('boolean',True,2),('null',None,2))
    for label,value,expected in object_values:
        mutated=copy.deepcopy(base_fixture); mutated['bearer']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-bearer-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    kind_values=(('valid','synthetic_text',0),('empty','',2),('array',[],2),
                 ('object',{},2),('number',1,2),('boolean',True,2),('null',None,2))
    for label,value,expected in kind_values:
        mutated=copy.deepcopy(base_fixture); mutated['bearer']['kind']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-bearer-kind-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    source_values=(('text','x',0),('text_array',['x'],0),('empty_text','',0),
                   ('empty_array',[],2),('mixed_array',['x',1],2),
                   ('object',{},2),('number',1,2),('boolean',True,2),('null',None,2))
    for label,value,expected in source_values:
        mutated=copy.deepcopy(base_fixture); mutated['bearer']['source']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-bearer-source-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    completeness_values=(('string','COMPLETE',0),('empty','',0),('array',[],2),
                         ('object',{},2),('number',1,2),('boolean',True,2),('null',None,2))
    for label,value,expected in completeness_values:
        mutated=copy.deepcopy(base_fixture); mutated['bearer']['completeness']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-bearer-completeness-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    expected_values=(('valid',base_fixture['expected'],0),('empty_object',{},2),
                     ('array',[],2),('string','x',2),('number',1,2),
                     ('boolean',True,2),('null',None,2))
    for label,value,expected in expected_values:
        mutated=copy.deepcopy(base_fixture); mutated['expected']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-expected-{label}','fixture_field_types',
                   'fixture_structure',mutated,expected)

    list_values=(('empty_array',[],0),('string_array',['x'],0),
                 ('mixed_array',['x',1],2),('string','x',2),('number',1,2),
                 ('boolean',True,2),('null',None,2),('object',{},2))
    for field in (*EXPECTED_CLAIM_FIELD_ORDER,'provenance'):
        for label,value,expected in list_values:
            mutated=copy.deepcopy(base_fixture); mutated['expected'][field]=copy.deepcopy(value)
            yield spec(f'EX-FIX-TYPE-expected-{field}-{label}','fixture_field_types',
                       'fixture_structure',mutated,expected)
    for field in ('forbidden_inferences','required_unknowns','properties','notes'):
        for label,value,expected in list_values:
            mutated=copy.deepcopy(base_fixture); mutated[field]=copy.deepcopy(value)
            yield spec(f'EX-FIX-TYPE-{field}-{label}','fixture_field_types',
                       'fixture_structure',mutated,expected)

    # validation-case.schema.json declares title as a string when present.
    for label,value,expected in (
            ('string','title',0),('empty','',0),('array',[],2),('object',{},2),
            ('number',1,2),('boolean',True,2),('null',None,2)):
        mutated=copy.deepcopy(base_fixture); mutated['title']=copy.deepcopy(value)
        yield spec(f'EX-FIX-TYPE-title-{label}','fixture_optional_field_types',
                   'fixture_structure',mutated,expected,
                   description='optional title must be a string when present')


def channel_placement_specs(bases):
    for fixture,_,base in bases:
        expected_claims=set(value for field in EXPECTED_CLAIM_FIELD_ORDER
                            for value in fixture['expected'][field])
        expected_provenance=set(fixture['expected']['provenance'])
        required_unknowns=set(fixture['required_unknowns'])
        forbidden=set(fixture['forbidden_inferences'])
        values=sorted(expected_claims|expected_provenance|required_unknowns|forbidden)
        for value_index,value in enumerate(values):
            for placement in PLACEMENTS:
                mutated=copy.deepcopy(base)
                for channel in ('claims','unknowns','provenance'):
                    mutated[channel]=[item for item in mutated[channel] if item!=value]
                    if channel in placement:
                        mutated[channel].append(value)
                passes=(
                    (value not in expected_claims or 'claims' in placement)
                    and (value not in expected_provenance or 'provenance' in placement)
                    and (value not in required_unknowns or 'unknowns' in placement)
                    and (value not in forbidden or 'claims' not in placement)
                )
                label='none' if not placement else '-'.join(placement)
                yield spec(
                    f'EX-CHANNEL-{fixture["fixture_id"]}-{value_index:02d}-{label}',
                    'requirement_channel_placement','candidate_grade',mutated,
                    0 if passes else 1,fixture,
                    description=f'place one declared value in {label}',
                )


def list_behavior_specs(bases):
    for fixture,_,base in bases:
        for channel in ('claims','unknowns','provenance'):
            reversed_candidate=copy.deepcopy(base)
            reversed_candidate[channel]=list(reversed(reversed_candidate[channel]))
            yield spec(f'EX-LIST-{fixture["fixture_id"]}-{channel}-reverse',
                       'duplicates_and_order','candidate_grade',reversed_candidate,0,fixture)
            if base[channel]:
                duplicated=copy.deepcopy(base); duplicated[channel].append(base[channel][0])
                yield spec(f'EX-LIST-{fixture["fixture_id"]}-{channel}-duplicate',
                           'duplicates_and_order','candidate_grade',duplicated,0,fixture)


def invariant_specs(base_flat,fixture):
    names=sorted(INVARIANT_REQUIRED)
    for index,states in enumerate(product(INVARIANT_STATES,repeat=len(names))):
        mutated=copy.deepcopy(base_flat); mutated['invariants']={}
        structural=False; any_false=False
        for name,state in zip(names,states):
            if state=='true': mutated['invariants'][name]=True
            elif state=='false':
                mutated['invariants'][name]=False; any_false=True
            elif state=='non_boolean':
                mutated['invariants'][name]='true'; structural=True
            else:
                structural=True
        expected=2 if structural else (1 if any_false else 0)
        yield spec(f'EX-INVARIANT-{index:04d}','invariant_combinations',
                   'candidate_grade',mutated,expected,fixture,
                   description=';'.join(f'{name}={state}' for name,state in zip(names,states)))


def uncertainty_specs(by_id):
    general=copy.deepcopy(by_id['SYM-001'][1])
    yield spec('EX-UNCERTAINTY-SYM-001-general-ambiguity',
               'uncertainty_and_alternatives','candidate_grade',general,0,by_id['SYM-001'][0])
    for fixture_id in ('SYM-012','SYM-017','WB-010'):
        fixture,structured,_=by_id[fixture_id]
        yield spec(f'EX-UNCERTAINTY-{fixture_id}-baseline',
                   'uncertainty_and_alternatives','candidate_grade',copy.deepcopy(structured),0,fixture)
        operations=[]
        missing_one=copy.deepcopy(structured); missing_one['interpretation']['alternatives'].pop(0)
        operations.append(('missing-one',missing_one))
        missing_all=copy.deepcopy(structured); missing_all['interpretation']['alternatives']=[]
        operations.append(('missing-all',missing_all))
        duplicate=copy.deepcopy(structured); node=copy.deepcopy(duplicate['interpretation']['alternatives'][0]); node['id']='alternatives-exhaustion-duplicate'; duplicate['interpretation']['alternatives'].append(node)
        operations.append(('duplicate',duplicate))
        for field,value in (('value','forged'),('rule_id','forged-rule'),('status','CANDIDATE')):
            mutated=copy.deepcopy(structured); mutated['interpretation']['alternatives'][0][field]=value
            operations.append((f'wrong-{field}',mutated))
        for label,mutated in operations:
            yield spec(f'EX-UNCERTAINTY-{fixture_id}-{label}',
                       'uncertainty_and_alternatives','candidate_grade',mutated,2,fixture)

    fixture,conflicted,_=by_id['WB-033']
    yield spec('EX-UNCERTAINTY-WB-033-baseline','uncertainty_and_alternatives',
               'candidate_grade',copy.deepcopy(conflicted),0,fixture)
    collapsed=copy.deepcopy(conflicted); collapsed['interpretation']['alternatives']=[]
    yield spec('EX-UNCERTAINTY-WB-033-collapsed','uncertainty_and_alternatives',
               'candidate_grade',collapsed,2,fixture)
    fixture,not_applicable,_=by_id['WB-026']
    yield spec('EX-UNCERTAINTY-WB-026-baseline','uncertainty_and_alternatives',
               'candidate_grade',copy.deepcopy(not_applicable),0,fixture)
    flattened=copy.deepcopy(not_applicable)
    assessment=next(node for node in flattened['interpretation']['assessments']
                    if node['status']=='NOT_APPLICABLE')
    assessment['truth_assessment']='FALSE'
    yield spec('EX-UNCERTAINTY-WB-026-flattened','uncertainty_and_alternatives',
               'candidate_grade',flattened,2,fixture)


def graph_specs(by_id):
    # Levels are enumerated against one existing candidate for every semantic
    # level produced by the corpus.
    representatives={}
    for fixture,structured,_ in by_id.values():
        for node in structured['interpretation']['candidates']:
            representatives.setdefault(node['level'],(fixture,structured,node['id']))
    values=('ANALYSIS','SYMBOL','SIGN','MESSAGE','IMPLICATION','INVALID',None)
    for original_level,(fixture,structured,node_id) in sorted(representatives.items()):
        for value in values:
            mutated=copy.deepcopy(structured)
            node=next(item for item in mutated['interpretation']['candidates'] if item['id']==node_id)
            node['level']=value
            expected=0 if value==original_level else 2
            label='null' if value is None else value.lower()
            yield spec(f'EX-GRAPH-LEVEL-{original_level}-{label}',
                       'structured_levels','candidate_grade',mutated,expected,fixture)

    fixture,structured,_=by_id['WB-001']
    observation=structured['interpretation']['observations'][0]
    mutations=(
        ('segment-negative','segment',-1,2),('segment-valid','segment',0,0),
        ('segment-string','segment','0',2),('start-negative','start',-1,2),
        ('start-valid','start',0,0),('start-null','start',None,2),
        ('end-negative','end',-1,2),('end-valid','end',observation['end'],0),
        ('end-too-large','end',observation['end']+1,2),
        ('text-valid','text',observation['text'],0),('text-forged','text','forged',2),
        ('kind-valid','kind','whole_segment',0),('kind-invalid','kind','forged',2),
    )
    for label,field,value,expected in mutations:
        mutated=copy.deepcopy(structured); mutated['interpretation']['observations'][0][field]=value
        yield spec(f'EX-GRAPH-SPAN-{label}','source_segments_and_spans',
                   'candidate_grade',mutated,expected,fixture)

    candidate_id=structured['interpretation']['candidates'][0]['id']
    dependency_cases=[]
    empty=copy.deepcopy(structured); empty['interpretation']['candidates'][0]['dependency_ids']=[]
    dependency_cases.append(('empty',empty,2))
    unknown=copy.deepcopy(structured); unknown['interpretation']['candidates'][0]['dependency_ids'].append('missing-node')
    dependency_cases.append(('unknown',unknown,2))
    self_dep=copy.deepcopy(structured); self_dep['interpretation']['candidates'][0]['dependency_ids'].append(candidate_id)
    dependency_cases.append(('self',self_dep,2))
    duplicate=copy.deepcopy(structured); deps=duplicate['interpretation']['candidates'][0]['dependency_ids']; deps.append(deps[0])
    dependency_cases.append(('duplicate',duplicate,0))
    reversed_deps=copy.deepcopy(structured); reversed_deps['interpretation']['candidates'][0]['dependency_ids'].reverse()
    dependency_cases.append(('reverse',reversed_deps,0))
    for label,mutated,expected in dependency_cases:
        yield spec(f'EX-GRAPH-DEPENDENCY-{label}','structured_dependencies',
                   'candidate_grade',mutated,expected,fixture)


def graph_presence_specs(by_id):
    fixture,structured,_=by_id['WB-040']
    required_interpretation=(
        'schema_version','engine_version','bearer','bearer_sha256','observations',
        'occurrences','history','rules','candidates','assessments','alternatives',
        'provenance_records','completeness','validation',
    )
    for field in required_interpretation:
        mutated=copy.deepcopy(structured); mutated['interpretation'].pop(field,None)
        yield spec(f'EX-GRAPH-PRESENCE-interpretation-{field}',
                   'structured_required_presence','candidate_grade',mutated,2,fixture)

    collections=(
        ('observations',('id','segment','start','end','text','kind'),'WB-040'),
        ('occurrences',('id','segment','start','end','text','role','family_id',
                        'family_value','rule_id','scope','dependency_ids',
                        'completeness','status'),'WB-040'),
        ('history',('id','segment','start','end','text','state','effective',
                    'supersedes_ids','rule_id','scope','dependency_ids',
                    'completeness','status'),'WB-041'),
        ('rules',('id','source','scope','evidence_ids','authority',
                  'convention_status'),'WB-001'),
        ('candidates',('id','value','level','rule_id','scope','dependency_ids',
                       'completeness','status','truth_assessment'),'WB-001'),
        ('assessments',('id','value','level','rule_id','scope','dependency_ids',
                        'completeness','status','truth_assessment'),'SYM-001'),
        ('alternatives',('id','value','level','rule_id','scope','dependency_ids',
                         'completeness','status','truth_assessment'),'SYM-012'),
        ('provenance_records',('id','value','level','rule_id','scope',
                               'dependency_ids','completeness','status',
                               'truth_assessment'),'WB-001'),
    )
    for collection,fields,fixture_id in collections:
        source_fixture,source_structured,_=by_id[fixture_id]
        if not source_structured['interpretation'][collection]:
            continue
        for field in fields:
            mutated=copy.deepcopy(source_structured)
            mutated['interpretation'][collection][0].pop(field,None)
            yield spec(f'EX-GRAPH-PRESENCE-{collection}-{field}',
                       'structured_required_presence','candidate_grade',
                       mutated,2,source_fixture)


def graph_status_truth_specs(by_id):
    status_values=(
        ('candidate','CANDIDATE',0),('ambiguous','AMBIGUOUS',0),
        ('conflicted','CONFLICTED',0),('not_applicable','NOT_APPLICABLE',0),
        ('observed','OBSERVED',0),('empty','',0),('null',None,2),
        ('boolean',True,2),('number',1,2),('array',[],2),('object',{},2),
    )
    truth_values=(
        ('unknown','UNKNOWN',0),('true','TRUE',0),('false','FALSE',0),
        ('not_applicable','NOT_APPLICABLE',0),('empty','',0),('null',None,2),
        ('boolean',True,2),('number',1,2),('array',[],2),('object',{},2),
    )
    representatives=(
        ('candidates','WB-001'),
        ('provenance_records','WB-001'),
    )
    for collection,fixture_id in representatives:
        fixture,structured,_=by_id[fixture_id]
        for label,value,expected in status_values:
            mutated=copy.deepcopy(structured)
            mutated['interpretation'][collection][0]['status']=copy.deepcopy(value)
            yield spec(f'EX-GRAPH-STATUS-{collection}-{label}',
                       'structured_statuses_and_truth','candidate_grade',
                       mutated,expected,fixture)
        for label,value,expected in truth_values:
            mutated=copy.deepcopy(structured)
            mutated['interpretation'][collection][0]['truth_assessment']=copy.deepcopy(value)
            yield spec(f'EX-GRAPH-TRUTH-{collection}-{label}',
                       'structured_statuses_and_truth','candidate_grade',
                       mutated,expected,fixture)

    # Explicit alternatives have an executable semantic constraint beyond the
    # schema's string type: their status must remain AMBIGUOUS.
    fixture,structured,_=by_id['SYM-012']
    for label,value,expected in status_values:
        mutated=copy.deepcopy(structured)
        mutated['interpretation']['alternatives'][0]['status']=copy.deepcopy(value)
        constrained_expected=0 if value=='AMBIGUOUS' else 2
        yield spec(f'EX-GRAPH-STATUS-alternatives-{label}',
                   'structured_statuses_and_truth','candidate_grade',mutated,
                   constrained_expected,fixture)
    for label,value,expected in truth_values:
        mutated=copy.deepcopy(structured)
        mutated['interpretation']['alternatives'][0]['truth_assessment']=copy.deepcopy(value)
        yield spec(f'EX-GRAPH-TRUTH-alternatives-{label}',
                   'structured_statuses_and_truth','candidate_grade',mutated,
                   expected,fixture)


def cli_specs(by_id):
    fixture,_,flat=by_id['WB-001']
    yield spec('EX-CLI-pass','cli_outcomes','cli',copy.deepcopy(flat),0,fixture)
    graded=copy.deepcopy(flat); graded['claims'].remove(fixture['expected']['messages'][0])
    yield spec('EX-CLI-graded-fail','cli_outcomes','cli',graded,1,fixture)
    structural=copy.deepcopy(flat); structural['claims']='not-an-array'
    yield spec('EX-CLI-structural-error','cli_outcomes','cli',structural,2,fixture)


def build_specs(fixtures_dir=FIXTURES,include_nfx=False):
    bases=load_bases(fixtures_dir,include_nfx)
    by_id={fixture['fixture_id']:(fixture,structured,flat)
           for fixture,structured,flat in bases}
    base_fixture,base_structured,base_flat=by_id['WB-001']
    specs=[]
    specs.extend(candidate_shape_specs(base_flat,base_structured))
    specs.extend(fixture_shape_specs(base_fixture))
    specs.extend(channel_placement_specs(bases))
    specs.extend(list_behavior_specs(bases))
    specs.extend(invariant_specs(base_flat,base_fixture))
    specs.extend(uncertainty_specs(by_id))
    specs.extend(graph_specs(by_id))
    specs.extend(graph_presence_specs(by_id))
    specs.extend(graph_status_truth_specs(by_id))
    specs.extend(cli_specs(by_id))
    if len(specs)>CASE_CEILING:
        raise ValueError(f'finite matrix has {len(specs)} cases above ceiling {CASE_CEILING}')
    case_ids=[item['case_id'] for item in specs]
    if len(case_ids)!=len(set(case_ids)):
        raise ValueError('finite matrix contains duplicate case IDs')
    return specs


def matrix_document(specs,fixtures_dir=FIXTURES,include_nfx=False):
    counts=Counter(item['domain'] for item in specs)
    fixture_count=len(load_fixture_documents(fixtures_dir,include_nfx))
    return {
        'matrix_version':MATRIX_VERSION,
        'status':'DECLARED_BEFORE_EXECUTION',
        'fixture_scope':(EXPANDED_FIXTURE_SCOPE if include_nfx
                         else ORIGINAL_FIXTURE_SCOPE),
        'fixture_count':fixture_count,
        'excluded_fixture_prefixes':([] if include_nfx
                                     else list(EXCLUDED_FIXTURE_PREFIXES)),
        'case_ceiling':CASE_CEILING,
        'planned_cases':len(specs),
        'domains':[
            {'name':name,'planned_cases':counts[name]}
            for name in sorted(counts)
        ],
        'finite_domains':{
            'channel_placements':[list(item) for item in PLACEMENTS],
            'invariant_fields':sorted(INVARIANT_REQUIRED),
            'invariant_states':list(INVARIANT_STATES),
            'structured_levels':['ANALYSIS','SYMBOL','SIGN','MESSAGE','IMPLICATION'],
            'cli_outcomes':['pass:0','graded_fail:1','structural_error:2'],
        },
        'pruning_rules':[
            'No arbitrary strings, unbounded lengths, arbitrary nesting or arbitrary object-key generation.',
            'Channel placement uses every declared required or forbidden value in each fixture and all eight channel subsets.',
            'Invariant enumeration is the full Cartesian product of four declared states across six required invariants.',
            'Structured graph fields use corpus-produced representatives for each declared semantic level and targeted source/dependency boundaries.',
            'The campaign stops at the first expectation discrepancy and records that payload for replay.',
        ],
        'out_of_scope':[
            'OCR, document parsing, image perception and unrestricted natural language',
            'operating-system sandboxing and resource states already bounded by the hardening pass',
            'all possible Unicode strings, JSON sizes, graph sizes and mathematical combinations',
            'semantic fixture creation or interpreter-rule modification',
        ],
    }


def run_cli(payload):
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'candidate.json'
        path.write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
        process=subprocess.run([sys.executable,str(RUNNER),str(path)],
                               capture_output=True,encoding='utf-8',timeout=10)
    stream=process.stdout if process.stdout.strip() else process.stderr
    try:
        report=json.loads(stream)
    except json.JSONDecodeError:
        report={'pass':False,'error':'validator output was not JSON'}
    return process.returncode,report


def evaluate(specification):
    kind=specification['kind']; payload=specification['payload']
    if kind=='candidate_structure':
        errors=validate_candidate_structure(payload)
        return (0 if not errors else 2),{'pass':not errors,'errors':errors}
    if kind=='fixture_structure':
        errors=validate_fixture_structure(payload)
        return (0 if not errors else 2),{'pass':not errors,'errors':errors}
    if kind=='candidate_grade':
        report,code=evaluate_candidate_against_fixture(
            payload,specification['fixture'],source_path='exhaustion:'+specification['case_id'])
        return code,report
    if kind=='cli':
        code,report=run_cli(payload)
        details=report.get('details')
        if isinstance(details,dict) and 'source' in details:
            report=copy.deepcopy(report)
            report['details']['source']='exhaustion:'+specification['case_id']
        return code,report
    raise ValueError(f'unknown case kind {kind}')


def run_campaign(fixtures_dir=FIXTURES,include_nfx=False):
    specs=build_specs(fixtures_dir,include_nfx)
    matrix=matrix_document(specs,fixtures_dir,include_nfx)
    rows=[]; discrepancy=None
    for item in specs:
        actual_code,report=evaluate(item)
        expected_code=item['expected_code']
        matched=actual_code==expected_code
        row={
            'case_id':item['case_id'],'domain':item['domain'],'kind':item['kind'],
            'description':item['description'],'payload_sha256':sha256(canonical_bytes(item['payload'])),
            'expected_code':expected_code,'actual_code':actual_code,
            'classification':'EXPECTED' if matched else 'DISCREPANCY',
            'actual_pass':report.get('pass'),
        }
        if report.get('error'): row['actual_error']=report['error']
        if report.get('errors'): row['actual_errors']=report['errors']
        if report.get('details'): row['actual_details']=report['details']
        if not matched:
            row['replay_payload']=item['payload']
            discrepancy=row
        rows.append(row)
        if discrepancy:
            break
    summary={
        'status':'PASS' if discrepancy is None else 'FAIL',
        'matrix_version':MATRIX_VERSION,'case_ceiling':CASE_CEILING,
        'planned_cases':len(specs),'executed_cases':len(rows),
        'expected_outcomes':sum(row['classification']=='EXPECTED' for row in rows),
        'discrepancies':sum(row['classification']=='DISCREPANCY' for row in rows),
        'stopped_early':discrepancy is not None,
        'first_discrepancy_case_id':discrepancy['case_id'] if discrepancy else None,
    }
    return matrix,rows,summary


def write_campaign(matrix,rows,summary,output_dir=DEFAULT_OUTPUT):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    matrix_path=output_dir/'exhaustion-matrix.json'
    cases_path=output_dir/'exhaustion-cases.jsonl'
    summary_path=output_dir/'exhaustion-summary.json'
    matrix_path.write_text(json.dumps(matrix,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    cases_path.write_text(''.join(
        json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
        for row in rows),encoding='utf-8')
    summary_path.write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return matrix_path,cases_path,summary_path


def main(argv=None):
    parser=argparse.ArgumentParser(description='Run the declared finite exhaustion matrix.')
    parser.add_argument('--output-dir',type=Path,default=DEFAULT_OUTPUT)
    args=parser.parse_args(argv)
    try:
        matrix,rows,summary=run_campaign()
        write_campaign(matrix,rows,summary,args.output_dir)
    except Exception as exc:
        print(json.dumps({'status':'ERROR','error':f'{type(exc).__name__}: {exc}'},indent=2),
              file=sys.stderr)
        return 2
    print(json.dumps(summary,indent=2,sort_keys=True))
    return 0 if summary['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
