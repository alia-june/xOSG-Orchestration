"""Finite-matrix declaration and corrected invariant-null regression."""
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from runner.exhaustion_campaign import (
    CASE_CEILING,EXCLUDED_FIXTURE_PREFIXES,EXPANDED_FIXTURE_SCOPE,
    ORIGINAL_FIXTURE_SCOPE,build_specs,evaluate,matrix_document,
)


specs_a=build_specs(); specs_b=build_specs()
matrix_a=matrix_document(specs_a); matrix_b=matrix_document(specs_b)
assert matrix_a==matrix_b
assert matrix_a['case_ceiling']==CASE_CEILING==12_000
assert matrix_a['matrix_version']=='1.1'
assert matrix_a['fixture_scope']==ORIGINAL_FIXTURE_SCOPE=='immutable_original_corpus'
assert matrix_a['fixture_count']==82
assert matrix_a['excluded_fixture_prefixes']==list(EXCLUDED_FIXTURE_PREFIXES)==['NFX-']
assert matrix_a['planned_cases']==10_547
assert matrix_a['planned_cases']<=matrix_a['case_ceiling']
assert sum(item['planned_cases'] for item in matrix_a['domains'])==10_547
assert [item['case_id'] for item in specs_a]==[item['case_id'] for item in specs_b]
assert not any('-NFX-' in item['case_id'] for item in specs_a)

# Declaration-only cumulative sizing: do not execute or publish this campaign.
expanded_specs=build_specs(include_nfx=True)
expanded_matrix=matrix_document(expanded_specs,include_nfx=True)
assert expanded_matrix['fixture_scope']==EXPANDED_FIXTURE_SCOPE
assert expanded_matrix['fixture_count']==94
assert expanded_matrix['excluded_fixture_prefixes']==[]
assert expanded_matrix['planned_cases']==11_312
assert expanded_matrix['planned_cases']-matrix_a['planned_cases']==765

null_case=next(item for item in specs_a
               if item['case_id']=='EX-CAND-TYPE-invariants-null')
actual_code,report=evaluate(null_case)
assert null_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert 'invariants must be an object' in report['errors']

expected_null_case=next(item for item in specs_a
                        if item['case_id']=='EX-FIX-TYPE-expected-null')
actual_code,report=evaluate(expected_null_case)
assert expected_null_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert 'expected must be an object' in report['errors']

title_array_case=next(item for item in specs_a
                      if item['case_id']=='EX-FIX-TYPE-title-array')
actual_code,report=evaluate(title_array_case)
assert title_array_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert 'title must be a string' in report['errors']

graph_level_case=next(item for item in specs_a
                      if item['case_id']=='EX-GRAPH-LEVEL-ANALYSIS-null')
actual_code,report=evaluate(graph_level_case)
assert graph_level_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert any('candidate level must be one of' in error
           for error in report['details']['errors'])

schema_presence_case=next(item for item in specs_a
                          if item['case_id']=='EX-GRAPH-PRESENCE-interpretation-schema_version')
actual_code,report=evaluate(schema_presence_case)
assert schema_presence_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert any('missing required interpretation fields' in error
           for error in report['details']['errors'])

occurrence_status_case=next(item for item in specs_a
                            if item['case_id']=='EX-GRAPH-PRESENCE-occurrences-status')
actual_code,report=evaluate(occurrence_status_case)
assert occurrence_status_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert any('missing required occurrences[0] fields: status' in error
           for error in report['details']['errors'])

candidate_status_case=next(item for item in specs_a
                           if item['case_id']=='EX-GRAPH-STATUS-candidates-null')
actual_code,report=evaluate(candidate_status_case)
assert candidate_status_case['expected_code']==2
assert actual_code==2
assert report['pass'] is False
assert any('candidates status must be a string' in error
           for error in report['details']['errors'])

# The finalized campaign must contain the complete declared matrix.
summary=json.loads((ROOT/'validation'/'exhaustion-summary.json').read_text(encoding='utf-8'))
rows=[json.loads(line) for line in
      (ROOT/'validation'/'exhaustion-cases.jsonl').read_text(encoding='utf-8').splitlines()]
assert summary['status']=='PASS' and summary['stopped_early'] is False
assert summary['matrix_version']=='1.1'
assert summary['executed_cases']==len(rows)==10_547
assert summary['expected_outcomes']==10_547 and summary['discrepancies']==0
assert summary['first_discrepancy_case_id'] is None
assert all(row['classification']=='EXPECTED' for row in rows)

print('finite exhaustion matrix, explicit 82-fixture ownership, and seven corrected contracts: PASS')
