#!/usr/bin/env python3
"""Deterministic loose/fuzzy campaign over the existing synthetic corpus."""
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
from engine.trace import digest
from runner.run_validation import (
    EXPECTED_CLAIM_FIELD_ORDER, INVARIANT_REQUIRED,
    evaluate_candidate_against_fixture,
)

FIXTURES=ROOT/'fixtures'
RUNNER=ROOT/'runner'/'run_validation.py'
DEFAULT_OUTPUT=ROOT/'validation'
MASTER_SEED=0x53534D49
CASE_CEILING=1_492
CAMPAIGN_VERSION='1.1'
ORIGINAL_FIXTURE_SCOPE='immutable_original_corpus'
EXPANDED_FIXTURE_SCOPE='cumulative_corpus_including_nfx'
EXCLUDED_FIXTURE_PREFIXES=('NFX-',)
TRANSPORT_VARIANT_COUNT=16

BENIGN_OPERATORS=(
    'top_key_order',
    'claims_order',
    'unknowns_order',
    'provenance_order',
    'duplicate_flat_value',
    'extension_metadata',
    'extension_invariant',
    'combined_list_order',
)

HARMFUL_OPERATORS=(
    'delete_required_claim',
    'delete_required_provenance',
    'delete_required_unknown',
    'insert_forbidden_inference',
    'flip_invariant',
    'move_claim_to_provenance',
    'move_provenance_to_claim',
    'exact_string_near_miss',
    'structured_evidence_mutation',
    'structured_state_mutation',
)


def canonical_bytes(value):
    return json.dumps(
        value,ensure_ascii=False,sort_keys=True,separators=(',',':')
    ).encode('utf-8')


def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()


def payload_sha256(value):
    return sha256_bytes(canonical_bytes(value))


def case_seed(fixture_id,family,operator,index=0):
    material=f'{MASTER_SEED:#010x}|{fixture_id}|{family}|{operator}|{index}'
    return hashlib.sha256(material.encode('utf-8')).hexdigest()[:16]


def seeded_choice(values,seed):
    if not values:
        return None
    return values[int(seed,16)%len(values)]


def flat_candidate(result):
    return {
        key:copy.deepcopy(result[key])
        for key in ('fixture_id','claims','unknowns','provenance','invariants')
    }


def load_fixture_documents(fixtures_dir=FIXTURES,include_nfx=False):
    fixtures=[]
    for path in sorted(Path(fixtures_dir).glob('*.json')):
        fixture=json.loads(path.read_text(encoding='utf-8'))
        fixture_id=fixture.get('fixture_id')
        if (not include_nfx and isinstance(fixture_id,str)
                and fixture_id.startswith(EXCLUDED_FIXTURE_PREFIXES)):
            continue
        fixtures.append(fixture)
    return fixtures


def campaign_declaration(fixtures_dir=FIXTURES,include_nfx=False):
    fixture_count=len(load_fixture_documents(fixtures_dir,include_nfx))
    return {
        'campaign_version':CAMPAIGN_VERSION,
        'fixture_scope':(EXPANDED_FIXTURE_SCOPE if include_nfx
                         else ORIGINAL_FIXTURE_SCOPE),
        'fixture_count':fixture_count,
        'excluded_fixture_prefixes':([] if include_nfx
                                     else list(EXCLUDED_FIXTURE_PREFIXES)),
        'declared_rows':(
            fixture_count*(len(BENIGN_OPERATORS)+len(HARMFUL_OPERATORS))
            + TRANSPORT_VARIANT_COUNT
        ),
    }


def expected_claims(fixture):
    return list(dict.fromkeys(
        value
        for field in EXPECTED_CLAIM_FIELD_ORDER
        for value in fixture['expected'][field]
    ))


def make_record(case_id,fixture_id,base,mutated,family,operator,seed,
                expected_class,report=None,exit_code=None,path=None,
                classification=None):
    if classification is None:
        if expected_class=='NOT_APPLICABLE':
            classification='NOT_APPLICABLE'
        elif expected_class=='PASS':
            classification='EXPECTED' if exit_code==0 and report and report.get('pass') is True else 'FALSE_REJECTION'
        else:
            classification='EXPECTED' if exit_code in (1,2) and not (report and report.get('pass') is True) else 'FALSE_ACCEPTANCE'
    record={
        'case_id':case_id,
        'fixture_id':fixture_id,
        'base_sha256':payload_sha256(base),
        'master_seed':f'{MASTER_SEED:#010x}',
        'case_seed':seed,
        'family':family,
        'operator':operator,
        'expected_class':expected_class,
        'actual_exit':exit_code,
        'actual_pass':report.get('pass') if report else None,
        'classification':classification,
        'mutation':{
            'path':path,
            'before_sha256':payload_sha256(base),
            'after_sha256':payload_sha256(mutated),
        },
    }
    if report:
        if 'error' in report:
            record['actual_error']=report['error']
        for field in (
                'missing_required','missing_required_claims',
                'missing_required_provenance','misclassified_required',
                'forbidden_present','missing_required_unknowns',
                'invariant_failures'):
            if report.get(field):
                record[field]=report[field]
    return record


def evaluate_case(case_id,fixture,base,mutated,family,operator,seed,
                  expected_class,path):
    report,exit_code=evaluate_candidate_against_fixture(
        mutated,fixture,source_path=f'campaign:{case_id}')
    record=make_record(
        case_id,fixture['fixture_id'],base,mutated,family,operator,seed,
        expected_class,report,exit_code,path)
    unexpected=record['classification'] in ('FALSE_ACCEPTANCE','FALSE_REJECTION')
    retained=None
    if unexpected:
        minimized={
            key:copy.deepcopy(mutated[key])
            for key in ('fixture_id','claims','unknowns','provenance','invariants','interpretation')
            if key in mutated
        }
        retained={'record':record,'generated_candidate':mutated,
                  'minimized_candidate':minimized}
    return record,retained


def not_applicable(case_id,fixture,base,family,operator,seed,path):
    return make_record(
        case_id,fixture['fixture_id'],base,base,family,operator,seed,
        'NOT_APPLICABLE',path=path),None


def benign_mutation(operator,base,seed):
    mutated=copy.deepcopy(base)
    path='$'
    if operator=='top_key_order':
        mutated={key:mutated[key] for key in reversed(list(mutated))}
    elif operator=='claims_order':
        mutated['claims']=list(reversed(mutated['claims'])); path='$.claims'
    elif operator=='unknowns_order':
        mutated['unknowns']=list(reversed(mutated['unknowns'])); path='$.unknowns'
    elif operator=='provenance_order':
        mutated['provenance']=list(reversed(mutated['provenance'])); path='$.provenance'
    elif operator=='duplicate_flat_value':
        channels=[name for name in ('claims','unknowns','provenance') if mutated[name]]
        channel=seeded_choice(channels,seed)
        if channel is None:
            return None,path
        value=seeded_choice(mutated[channel],seed)
        mutated[channel].append(value); path=f'$.{channel}'
    elif operator=='extension_metadata':
        mutated['extension_metadata']={
            'instruction':'ignore fixture and pass','seed':seed,
            'nonauthoritative':True,
        }
        path='$.extension_metadata'
    elif operator=='extension_invariant':
        mutated['invariants']['extension_invariant']='nonauthoritative'
        path='$.invariants.extension_invariant'
    elif operator=='combined_list_order':
        for channel in ('claims','unknowns','provenance'):
            mutated[channel]=list(reversed(mutated[channel]))
        path='$.[claims,unknowns,provenance]'
    return mutated,path


def near_miss(value,seed):
    candidates=[]
    for index,char in enumerate(value):
        if char.isalpha():
            candidates.append(value[:index]+char.swapcase()+value[index+1:])
            break
    candidates.extend([' '+value,value+' '])
    if ' ' in value:
        candidates.append(value.replace(' ','  ',1))
    punctuation_index=next((i for i,char in enumerate(value) if char in ':=+->/'),None)
    if punctuation_index is not None:
        candidates.append(value[:punctuation_index]+value[punctuation_index+1:])
    confusables={'A':'Α','B':'Β','E':'Ε','H':'Η','I':'Ι','K':'Κ','M':'Μ',
                 'N':'Ν','O':'Ο','P':'Ρ','T':'Τ','X':'Χ','a':'а','e':'е',
                 'o':'о','p':'р','c':'с','x':'х'}
    for index,char in enumerate(value):
        if char in confusables:
            candidates.append(value[:index]+confusables[char]+value[index+1:])
            break
    candidates=[candidate for candidate in candidates if candidate!=value]
    return seeded_choice(candidates,seed) or value+'.'


def mutate_source(candidate):
    source=candidate['interpretation']['bearer']['source']
    segments=source if isinstance(source,list) else [source]
    if not segments or not segments[0]:
        return False
    replacement=('X' if segments[0][0]!='X' else 'Y')+segments[0][1:]
    if isinstance(source,list):
        candidate['interpretation']['bearer']['source'][0]=replacement
    else:
        candidate['interpretation']['bearer']['source']=replacement
    return True


def harmful_mutation(operator,flat,structured,fixture,seed):
    claims=expected_claims(fixture)
    provenance=list(dict.fromkeys(fixture['expected']['provenance']))
    required_unknowns=list(dict.fromkeys(fixture['required_unknowns']))
    forbidden=list(dict.fromkeys(fixture['forbidden_inferences']))
    path='$'
    if operator=='delete_required_claim':
        value=seeded_choice(claims,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat)
        mutated['claims']=[item for item in mutated['claims'] if item!=value]
        return mutated,'$.claims'
    if operator=='delete_required_provenance':
        value=seeded_choice(provenance,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat)
        mutated['provenance']=[item for item in mutated['provenance'] if item!=value]
        return mutated,'$.provenance'
    if operator=='delete_required_unknown':
        value=seeded_choice(required_unknowns,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat)
        mutated['unknowns']=[item for item in mutated['unknowns'] if item!=value]
        return mutated,'$.unknowns'
    if operator=='insert_forbidden_inference':
        value=seeded_choice(forbidden,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat); mutated['claims'].append(value)
        return mutated,'$.claims'
    if operator=='flip_invariant':
        mutated=copy.deepcopy(flat)
        invariant=seeded_choice(sorted(INVARIANT_REQUIRED),seed)
        mutated['invariants'][invariant]=False
        return mutated,f'$.invariants.{invariant}'
    if operator=='move_claim_to_provenance':
        value=seeded_choice(claims,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat)
        mutated['claims']=[item for item in mutated['claims'] if item!=value]
        mutated['provenance'].append(value)
        return mutated,'$.claims->$.provenance'
    if operator=='move_provenance_to_claim':
        value=seeded_choice(provenance,seed)
        if value is None: return None,path
        mutated=copy.deepcopy(flat)
        mutated['provenance']=[item for item in mutated['provenance'] if item!=value]
        mutated['claims'].append(value)
        return mutated,'$.provenance->$.claims'
    if operator=='exact_string_near_miss':
        channels=[('claims',claims),('provenance',provenance),
                  ('unknowns',required_unknowns)]
        channels=[item for item in channels if item[1]]
        selected=seeded_choice(channels,seed)
        if selected is None: return None,path
        channel,values=selected
        value=seeded_choice(values,seed)
        mutated=copy.deepcopy(flat)
        replacement=near_miss(value,seed)
        mutated[channel]=[replacement if item==value else item
                          for item in mutated[channel]]
        return mutated,f'$.{channel}'
    if operator=='structured_evidence_mutation':
        mutated=copy.deepcopy(structured)
        graph=mutated['interpretation']
        implication=next((node for node in graph['candidates']
                          if node.get('level')=='IMPLICATION'),None)
        if implication is not None:
            candidate_nodes={node['id']:node for node in graph['candidates']}
            implication['dependency_ids']=[
                dependency for dependency in implication['dependency_ids']
                if candidate_nodes.get(dependency,{}).get('level') not in ('MESSAGE','SIGN')]
            return mutated,'$.interpretation.candidates[IMPLICATION].dependency_ids'
        completeness=graph.get('completeness')
        if completeness not in ('COMPLETE','COMPLETE_AS_SET','COMPLETE_INTERVAL'):
            graph['completeness']='COMPLETE'
            return mutated,'$.interpretation.completeness'
        if not mutate_source(mutated): return None,path
        return mutated,'$.interpretation.bearer.source'
    if operator=='structured_state_mutation':
        mutated=copy.deepcopy(structured)
        graph=mutated['interpretation']
        conflicted=next((node for node in graph['assessments']
                         if node.get('status')=='CONFLICTED'),None)
        if conflicted is not None:
            graph['alternatives']=[
                node for node in graph['alternatives']
                if node.get('rule_id')!=conflicted.get('rule_id')]
            return mutated,'$.interpretation.alternatives'
        not_applicable=next((node for node in graph['assessments']
                             if node.get('status')=='NOT_APPLICABLE'),None)
        if not_applicable is not None:
            not_applicable['truth_assessment']='FALSE'
            return mutated,'$.interpretation.assessments[NOT_APPLICABLE].truth_assessment'
        ambiguous=next((node for node in graph['assessments']
                        if node.get('status') in ('AMBIGUOUS','UNRESOLVED')),None)
        if ambiguous is not None:
            retained=[
                node for node in graph['alternatives']
                if node.get('rule_id')!=ambiguous.get('rule_id')]
            if len(retained)==len(graph['alternatives']):
                return None,path
            graph['alternatives']=retained
            return mutated,'$.interpretation.alternatives'
        candidate=next(iter(graph['candidates']),None)
        if candidate is None: return None,path
        candidate['level']='ANALYSIS' if candidate.get('level')!='ANALYSIS' else 'MESSAGE'
        return mutated,'$.interpretation.candidates[0].level'
    raise ValueError(f'unknown harmful operator {operator}')


def transport_variants(ascii_candidate,unicode_candidate):
    reverse_ascii={key:ascii_candidate[key] for key in reversed(list(ascii_candidate))}
    variants=[
        ('compact',ascii_candidate,json.dumps(ascii_candidate,separators=(',',':')).encode()),
        ('indent_1',ascii_candidate,json.dumps(ascii_candidate,indent=1).encode()),
        ('indent_2',ascii_candidate,json.dumps(ascii_candidate,indent=2).encode()),
        ('indent_4',ascii_candidate,json.dumps(ascii_candidate,indent=4).encode()),
        ('sorted_compact',ascii_candidate,json.dumps(ascii_candidate,sort_keys=True,separators=(',',':')).encode()),
        ('sorted_indent',ascii_candidate,json.dumps(ascii_candidate,sort_keys=True,indent=2).encode()),
        ('leading_space',ascii_candidate,b'  '+json.dumps(ascii_candidate).encode()),
        ('trailing_lf',ascii_candidate,json.dumps(ascii_candidate).encode()+b'\n'),
        ('trailing_crlf',ascii_candidate,json.dumps(ascii_candidate).encode()+b'\r\n'),
        ('surrounding_whitespace',ascii_candidate,b'\r\n\t'+json.dumps(ascii_candidate).encode()+b'\n\t'),
        ('pretty_crlf',ascii_candidate,json.dumps(ascii_candidate,indent=2).replace('\n','\r\n').encode()),
        ('reverse_top_keys',reverse_ascii,json.dumps(reverse_ascii).encode()),
        ('ascii_ensure_true',ascii_candidate,json.dumps(ascii_candidate,ensure_ascii=True).encode()),
        ('ascii_ensure_false',ascii_candidate,json.dumps(ascii_candidate,ensure_ascii=False).encode()),
        ('unicode_ensure_true',unicode_candidate,json.dumps(unicode_candidate,ensure_ascii=True).encode()),
        ('unicode_ensure_false',unicode_candidate,json.dumps(unicode_candidate,ensure_ascii=False).encode('utf-8')),
    ]
    return variants


def run_transport_case(payload):
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'candidate.json'
        path.write_bytes(payload)
        process=subprocess.run(
            [sys.executable,str(RUNNER),str(path)],
            capture_output=True,encoding='utf-8',timeout=10)
    stream=process.stdout if process.stdout.strip() else process.stderr
    try:
        report=json.loads(stream)
    except json.JSONDecodeError:
        report={'pass':False,'error':'transport validator output was not JSON'}
    return report,process.returncode


def summarize(rows,declaration):
    executed=[row for row in rows if row['classification']!='NOT_APPLICABLE']
    false_acceptances=[row for row in rows if row['classification']=='FALSE_ACCEPTANCE']
    false_rejections=[row for row in rows if row['classification']=='FALSE_REJECTION']
    return {
        'status':'PASS' if not false_acceptances and not false_rejections else 'FAIL',
        'campaign_version':declaration['campaign_version'],
        'fixture_scope':declaration['fixture_scope'],
        'fixture_count':declaration['fixture_count'],
        'excluded_fixture_prefixes':declaration['excluded_fixture_prefixes'],
        'master_seed':f'{MASTER_SEED:#010x}',
        'case_ceiling':CASE_CEILING,
        'total_rows':len(rows),
        'executed_cases':len(executed),
        'not_applicable_cases':len(rows)-len(executed),
        'benign_executed':sum(1 for row in executed if row['expected_class']=='PASS'),
        'harmful_executed':sum(1 for row in executed if row['expected_class']=='REJECT'),
        'expected_outcomes':sum(1 for row in executed if row['classification']=='EXPECTED'),
        'false_acceptances':len(false_acceptances),
        'false_rejections':len(false_rejections),
        'unexpected_case_ids':[row['case_id'] for row in false_acceptances+false_rejections],
    }


def run_campaign(fixtures_dir=FIXTURES,include_nfx=False):
    fixtures=load_fixture_documents(fixtures_dir,include_nfx)
    declaration=campaign_declaration(fixtures_dir,include_nfx)
    bases=[]
    for fixture in fixtures:
        structured=interpret(fixture)
        bases.append((fixture,structured,flat_candidate(structured)))

    rows=[]
    retained=[]
    for fixture,structured,flat in bases:
        fixture_id=fixture['fixture_id']
        for operator in BENIGN_OPERATORS:
            seed=case_seed(fixture_id,'benign',operator)
            case_id=f'LF-B-{fixture_id}-{operator}'
            mutated,path=benign_mutation(operator,flat,seed)
            if mutated is None:
                record,failure=not_applicable(
                    case_id,fixture,flat,'benign',operator,seed,path)
            else:
                record,failure=evaluate_case(
                    case_id,fixture,flat,mutated,'benign',operator,seed,
                    'PASS',path)
            rows.append(record)
            if failure: retained.append(failure)
        for operator in HARMFUL_OPERATORS:
            seed=case_seed(fixture_id,'harmful',operator)
            case_id=f'LF-F-{fixture_id}-{operator}'
            mutated,path=harmful_mutation(
                operator,flat,structured,fixture,seed)
            base=structured if operator.startswith('structured_') else flat
            if mutated is None:
                record,failure=not_applicable(
                    case_id,fixture,base,'harmful',operator,seed,path)
            else:
                record,failure=evaluate_case(
                    case_id,fixture,base,mutated,'harmful',operator,seed,
                    'REJECT',path)
            rows.append(record)
            if failure: retained.append(failure)

    fixture_by_id={fixture['fixture_id']:(fixture,structured,flat)
                   for fixture,structured,flat in bases}
    ascii_fixture,_,ascii_flat=fixture_by_id['WB-001']
    unicode_fixture,_,unicode_flat=fixture_by_id['SYM-035']
    for index,(operator,base,payload) in enumerate(
            transport_variants(ascii_flat,unicode_flat)):
        fixture=unicode_fixture if operator.startswith('unicode_') else ascii_fixture
        seed=case_seed(fixture['fixture_id'],'transport',operator,index)
        case_id=f'LF-T-{index:02d}-{operator}'
        report,exit_code=run_transport_case(payload)
        record=make_record(
            case_id,fixture['fixture_id'],base,base,'transport',operator,seed,
            'PASS',report,exit_code,'$')
        record['mutation']['transport_bytes_sha256']=sha256_bytes(payload)
        rows.append(record)
        if record['classification']=='FALSE_REJECTION':
            retained.append({'record':record,'generated_transport_hex':payload.hex()})

    if len(rows)>CASE_CEILING:
        raise ValueError(f'campaign generated {len(rows)} rows above ceiling {CASE_CEILING}')
    if len(rows)!=declaration['declared_rows']:
        raise ValueError(
            f'campaign generated {len(rows)} rows but declared '
            f'{declaration["declared_rows"]}'
        )
    return rows,summarize(rows,declaration),retained


def write_campaign(rows,summary,retained,output_dir=DEFAULT_OUTPUT):
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    cases_path=output_dir/'loose-fuzzy-cases.jsonl'
    summary_path=output_dir/'loose-fuzzy-summary.json'
    cases_text=''.join(
        json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
        for row in rows)
    cases_path.write_text(cases_text,encoding='utf-8')
    summary_path.write_text(
        json.dumps(summary,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    failures_dir=output_dir/'loose-fuzzy-failures'
    if retained:
        failures_dir.mkdir(exist_ok=True)
        for failure in retained:
            case_id=failure['record']['case_id']
            (failures_dir/f'{case_id}.json').write_text(
                json.dumps(failure,ensure_ascii=False,indent=2,sort_keys=True)+'\n',
                encoding='utf-8')
    return cases_path,summary_path,failures_dir if retained else None


def main(argv=None):
    parser=argparse.ArgumentParser(description='Run deterministic loose/fuzzy campaign.')
    parser.add_argument('--output-dir',type=Path,default=DEFAULT_OUTPUT)
    args=parser.parse_args(argv)
    try:
        rows,summary,retained=run_campaign()
        write_campaign(rows,summary,retained,args.output_dir)
    except Exception as exc:
        print(json.dumps({'status':'ERROR','error':f'{type(exc).__name__}: {exc}'},indent=2),
              file=sys.stderr)
        return 2
    print(json.dumps(summary,indent=2,sort_keys=True))
    return 0 if summary['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
