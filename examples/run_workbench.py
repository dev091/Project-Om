"""Run a bounded Project Om verification batch, NOT model agents or a daemon.

python -m examples.run_workbench --output /tmp/om-work --source-revision <commit>
"""
from __future__ import annotations
from pathlib import Path
import argparse
from datetime import datetime, timezone
import json
import sys
import uuid

from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report
from src.council.repository_trust import load_repository_authority


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source-revision', required=True)
    parser.add_argument('--ledger', type=Path, required=True,
                        help='externally owned durable ledger; never created inside output')
    parser.add_argument('--expected-ledger-head', required=True,
                        help='authenticated head from an external operations record')
    parser.add_argument('--allocation', type=Path, required=True)
    parser.add_argument('--allocation-sha256', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = args.output.absolute()
    authority = load_repository_authority(root, revision=args.source_revision)
    run_id = f"workbench-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}-{uuid.uuid4().hex}"
    tasks = [
        WorkTask('compile', (sys.executable, 'examples/verified_task.py', 'compile'),
                 owner_role='build-verification', source_path='examples/verified_task.py'),
        WorkTask('improvement-tests', (sys.executable, 'examples/verified_task.py', 'improvement-tests'),
                 ('compile',), 'regression-verification', 'examples/verified_task.py'),
        WorkTask('numerical-example', (sys.executable, 'examples/run_protected_evaluation.py',
                                      '--output', '{workbench_output}/numerical',
                                      '--source-revision', args.source_revision,
                                      '--ledger', str(args.ledger.resolve()),
                                      '--expected-ledger-head', args.expected_ledger_head,
                                      '--allocation', str(args.allocation.resolve()),
                                      '--allocation-sha256', args.allocation_sha256,
                                      '--run-id', run_id),
                 ('compile',), 'numerical-verification', 'examples/run_protected_evaluation.py',
                 ('numerical/evaluation.json', 'numerical/learning-ledger.jsonl',
                  'numerical/ledger-entry.json', 'numerical/ledger-head.json',
                  'numerical/checksum-index.json', 'numerical/verification.json',
                  'numerical/runtime-identity.json', 'numerical/case-allocation.json',
                  'numerical/commands.json', 'numerical/clean-status.json',
                  'numerical/frozen-candidates.json', 'numerical/candidate-inputs.json',
                  'numerical/euler-8-execution.json', 'numerical/euler-16-execution.json',
                  'numerical/heun-8-execution.json')),
    ]
    report = run_batch(tasks, root=root, output_dir=out, authority=authority,
                       limits=WorkLimits(), run_id=run_id)
    # Verify the exact persisted representation, not a pre-serialization object.
    persisted = json.loads((out / 'report.json').read_text(encoding='utf-8'))
    verified = verify_batch_report(persisted, out, authority)
    print(json.dumps({'run_id': run_id, 'all_succeeded': report['all_succeeded'], 'logs_verified': verified,
                      'commands': [{'id': t['task_id'], 'status': t['status'], 'pid': t['pid']}
                                   for t in report['tasks']],
                      'independent_model_agents_started': report['independent_model_agents_started'],
                      'report_sha256': report['report_sha256']}, indent=2))
    raise SystemExit(0 if report['all_succeeded'] and verified else 1)


if __name__ == '__main__': main()
