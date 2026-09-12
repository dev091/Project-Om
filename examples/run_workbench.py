"""Run a bounded Project Om verification batch, NOT model agents or a daemon.

python -m examples.run_workbench --output /tmp/om-work --source-revision <commit>
"""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import sys

from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report
from src.council.repository_trust import load_repository_authority


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-revision', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output.absolute()
    authority = load_repository_authority(root, revision=args.source_revision)
    tasks = [
        WorkTask('compile', (sys.executable, '-m', 'compileall', '-q', 'src'),
                 owner_role='build-verification'),
        WorkTask('improvement-tests', (sys.executable, '-m', 'unittest', 'discover', '-s', 'tests',
                                      '-p', 'test_self_improvement.py', '-v'), ('compile',), 'regression-verification'),
        WorkTask('numerical-example', (sys.executable, '-m', 'examples.self_improvement_cycle',
                                      '--output', str(out / 'numerical'), '--source-revision', args.source_revision,
                                      '--ledger', str(out / 'development-learning-ledger.jsonl'),
                                      '--expected-ledger-head', '0' * 64),
                 ('compile',), 'numerical-verification'),
    ]
    report = run_batch(tasks, root=root, output_dir=out, authority=authority,
                       limits=WorkLimits())
    verified = verify_batch_report(report, out, authority)
    print(json.dumps({'all_succeeded': report['all_succeeded'], 'logs_verified': verified,
                      'commands': [{'id': t['task_id'], 'status': t['status'], 'pid': t['pid']}
                                   for t in report['tasks']],
                      'independent_model_agents_started': report['independent_model_agents_started'],
                      'report_sha256': report['report_sha256']}, indent=2))
    raise SystemExit(0 if report['all_succeeded'] and verified else 1)


if __name__ == '__main__': main()
