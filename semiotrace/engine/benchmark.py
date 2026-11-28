#!/usr/bin/env python3
"""Deterministic benchmark runner for the synthetic SSMI fixture corpus.

The default CLI preserves evidence-collection behavior: a completed benchmark
returns zero even when semantic fixture failures are recorded. Use
--require-all-pass when a fixture failure must produce exit code one.

Importing this module performs no benchmark work and writes no reports.
"""
from pathlib import Path
import argparse
import json
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
ENGINE=ROOT/'engine'/'minimal_interpreter.py'
RUNNER=ROOT/'runner'/'run_validation.py'
FIXTURES=ROOT/'fixtures'
OUTPUT_DIR=ROOT/'engine'
ENGINE_LABEL='semantic-symbol-interpreter/0.2.4'
DEFAULT_TIMEOUT=10
MAX_DIAGNOSTIC_CHARS=4_096


def fixture_identity(path):
    """Read the declared identity when possible; retain a filename fallback."""
    path=Path(path)
    try:
        value=json.loads(path.read_text(encoding='utf-8')).get('fixture_id')
    except (OSError,json.JSONDecodeError,AttributeError):
        value=None
    return value if isinstance(value,str) and value else path.stem.upper()


def _base_row(fixture):
    fixture=Path(fixture)
    return {'fixture_id':fixture_identity(fixture),'fixture_file':fixture.name}


def _bounded_diagnostic(value):
    text=(value or '').strip()
    if len(text)<=MAX_DIAGNOSTIC_CHARS:
        return text,False
    marker='...[truncated]'
    return text[:MAX_DIAGNOSTIC_CHARS-len(marker)]+marker,True


def _failure(fixture,stage,kind,*,message=None,exit_code=None,
             diagnostic_truncated=False):
    row={**_base_row(fixture),'pass':False,'failure_stage':stage,
         'failure_kind':kind}
    if message:
        bounded,truncated=_bounded_diagnostic(message)
        row['error']=bounded
        diagnostic_truncated=diagnostic_truncated or truncated
    if exit_code is not None:
        row['exit_code']=exit_code
    if diagnostic_truncated:
        row['diagnostic_truncated']=True
    return row


def _parse_validator_report(process,fixture):
    payload=process.stdout if process.stdout and process.stdout.strip() else process.stderr
    if not payload or not payload.strip():
        return None,_failure(
            fixture,'validator','empty_report',exit_code=process.returncode,
            message='validator produced no JSON report')
    try:
        report=json.loads(payload)
    except json.JSONDecodeError as exc:
        return None,_failure(
            fixture,'validator','invalid_json',exit_code=process.returncode,
            message=f'validator report is not JSON: line {exc.lineno}, column {exc.colno}: {exc.msg}')
    if not isinstance(report,dict):
        return None,_failure(
            fixture,'validator','invalid_report_shape',exit_code=process.returncode,
            message='validator report top level must be an object')
    return report,None


def run_fixture(fixture,*,engine=ENGINE,runner=RUNNER,timeout=DEFAULT_TIMEOUT,
                executor=subprocess.run):
    """Run one fixture and return exactly one normalized benchmark row."""
    fixture=Path(fixture)
    base=_base_row(fixture)
    with tempfile.TemporaryDirectory() as td:
        candidate=Path(td)/'candidate.json'
        engine_command=[sys.executable,str(engine),str(fixture),'-o',str(candidate)]
        try:
            engine_result=executor(
                engine_command,capture_output=True,encoding='utf-8',timeout=timeout)
        except subprocess.TimeoutExpired:
            return _failure(fixture,'engine','timeout',
                            message=f'engine timeout after {timeout} seconds')
        except Exception as exc:
            return _failure(fixture,'engine','execution_exception',
                            message=f'{type(exc).__name__}: {exc}')
        if engine_result.returncode!=0:
            diagnostic,truncated=_bounded_diagnostic(
                engine_result.stderr or engine_result.stdout)
            return _failure(
                fixture,'engine','process_error',exit_code=engine_result.returncode,
                message=diagnostic or 'engine exited without a diagnostic',
                diagnostic_truncated=truncated)
        if not candidate.is_file():
            return _failure(
                fixture,'engine','missing_candidate',
                message='engine exited successfully without creating candidate output')

        validator_command=[sys.executable,str(runner),str(candidate)]
        try:
            validator_result=executor(
                validator_command,capture_output=True,encoding='utf-8',timeout=timeout)
        except subprocess.TimeoutExpired:
            return _failure(fixture,'validator','timeout',
                            message=f'validator timeout after {timeout} seconds')
        except Exception as exc:
            return _failure(fixture,'validator','execution_exception',
                            message=f'{type(exc).__name__}: {exc}')

        report,error=_parse_validator_report(validator_result,fixture)
        if error:
            return error
        report=dict(report)
        if isinstance(report.get('error'),str):
            report['error'],truncated=_bounded_diagnostic(report['error'])
            if truncated:
                report['diagnostic_truncated']=True
        reported_id=report.get('fixture_id')
        if reported_id is not None and reported_id!=base['fixture_id']:
            row=_failure(
                fixture,'validator','fixture_identity_mismatch',
                message=f'validator reported fixture_id {reported_id!r}')
            row['validator_exit_code']=validator_result.returncode
            return row
        report['fixture_id']=base['fixture_id']
        report['fixture_file']=base['fixture_file']
        if 'source' in report:
            report['source']='candidate.json'
        report['validator_exit_code']=validator_result.returncode

        original_pass=report.get('pass')
        if validator_result.returncode==0 and original_pass is True:
            return report
        if validator_result.returncode==1 and original_pass is not True:
            report['pass']=False
            report['failure_stage']='grading'
            report['failure_kind']='semantic_failure'
            return report
        if validator_result.returncode==2 and original_pass is not True:
            report['pass']=False
            report['failure_stage']='validator'
            report['failure_kind']='structural_error'
            return report
        report['pass']=False
        report['failure_stage']='validator'
        report['failure_kind']='inconsistent_exit_status'
        report.setdefault(
            'error',
            f'validator exit {validator_result.returncode} disagrees with report pass={original_pass!r}')
        return report


def build_report(fixtures,*,engine=ENGINE,runner=RUNNER,timeout=DEFAULT_TIMEOUT,
                 executor=subprocess.run,engine_label=ENGINE_LABEL):
    """Run a deterministic fixture collection and build the complete report."""
    ordered=sorted((Path(path) for path in fixtures),key=lambda path:(path.name.lower(),str(path)))
    rows=[run_fixture(path,engine=engine,runner=runner,timeout=timeout,
                      executor=executor) for path in ordered]
    passed=sum(1 for row in rows if row.get('pass') is True)
    count=len(rows)
    return {
        'engine':engine_label,
        'fixture_count':count,
        'passed':passed,
        'failed':count-passed,
        'pass_pct':round(100*passed/count,1) if count else 0.0,
        'results':rows,
    }


def render_markdown(report):
    """Render the human report from the authoritative in-memory JSON report."""
    lines=[
        '# Minimal interpreter benchmark','',
        f"Engine: **{report['engine']}**",
        f"Fixtures: **{report['fixture_count']}**",
        f"Passed: **{report['passed']}**",
        f"Failed: **{report['failed']}**",
        f"Pass rate: **{report['pass_pct']}%**",'',
        'This is a narrow rule-based baseline over structured synthetic bearer input; failures are preserved as development evidence.',
        'A completed benchmark does not establish real-world perception, unrestricted interpretation or comprehensive domain coverage.','',
    ]
    failures=[row for row in report['results'] if row.get('pass') is not True]
    if not failures:
        lines.extend(['No fixture failures recorded.',''])
    for row in failures:
        missing=len(row.get('missing_required',[]))
        forbidden=len(row.get('forbidden_present',[]))
        unknowns=len(row.get('missing_required_unknowns',[]))
        stage=row.get('failure_stage','grading')
        kind=row.get('failure_kind','semantic_failure')
        error=row.get('error',row.get('engine_error','none'))
        lines.append(
            f"- {row.get('fixture_id',row.get('fixture_file'))}: FAIL — "
            f"stage {stage}, kind {kind}, missing {missing}, forbidden {forbidden}, "
            f"unknowns {unknowns}, error {error}")
    return '\n'.join(lines)+'\n'


def write_reports(report,output_dir=OUTPUT_DIR):
    """Write JSON and Markdown reports to an explicitly selected directory."""
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    json_path=output_dir/'benchmark-report.json'
    markdown_path=output_dir/'benchmark-report.md'
    json_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    markdown_path.write_text(render_markdown(report),encoding='utf-8')
    return json_path,markdown_path


def summary(report):
    return {key:report[key] for key in ('engine','fixture_count','passed','failed','pass_pct')}


def exit_code_for_report(report,require_all_pass=False):
    return 1 if require_all_pass and report['failed'] else 0


def main(argv=None,*,fixtures=None,output_dir=None,executor=subprocess.run):
    parser=argparse.ArgumentParser(description='Run the synthetic SSMI benchmark.')
    parser.add_argument(
        '--require-all-pass',action='store_true',
        help='Return exit code 1 when any fixture fails; default completed-run exit is 0.')
    args=parser.parse_args(argv)
    try:
        selected=list(fixtures) if fixtures is not None else list(FIXTURES.glob('*.json'))
        report=build_report(selected,executor=executor)
        write_reports(report,OUTPUT_DIR if output_dir is None else output_dir)
    except Exception as exc:
        reason,truncated=_bounded_diagnostic(str(exc))
        print(json.dumps({'pass':False,'error':'benchmark failed to complete',
                          'details':{'type':type(exc).__name__,'reason':reason,
                                     'diagnostic_truncated':truncated}},indent=2),
              file=sys.stderr)
        return 2
    print(json.dumps(summary(report),indent=2))
    return exit_code_for_report(report,args.require_all_pass)


if __name__=='__main__':
    raise SystemExit(main())
