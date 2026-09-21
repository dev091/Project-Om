import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import subprocess
from hashlib import sha256

from src.council.workbench import WorkLimits, WorkTask, run_batch, snapshot, verify_batch_report
from src.council.repository_trust import load_repository_authority


@unittest.skipUnless(os.name == 'posix', 'POSIX process-group supervisor')
class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'repo'; self.root.mkdir()
        (self.root / 'source.py').write_text('# test fixture\n')
        (self.root / 'fixture_task.py').write_text(
            """import os, subprocess, sys, time
from pathlib import Path
action = sys.argv[1]
if action == 'ok': print(sys.argv[2] if len(sys.argv) > 2 else 'ok')
elif action == 'fail': raise RuntimeError('test fixture')
elif action == 'sleep': time.sleep(float(sys.argv[2]))
elif action == 'output': print('x' * int(sys.argv[2]))
elif action == 'mutate': Path('source.py').write_text('changed')
elif action == 'delete': Path('source.py').unlink()
elif action == 'artifact': Path(sys.argv[2]).write_text('artifact')
elif action == 'env': print(os.getenv('OM_TEST_SECRET', 'ABSENT'))
elif action == 'child':
    subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(10)'])
    print('parent exit')
else: raise RuntimeError('unknown fixture action')
"""
        )
        policy = self.root / 'policy.json'; policy.write_text(json.dumps({'replay_tolerance': 1e-12}))
        subprocess.run(['git','init','-q'],cwd=self.root,check=True)
        subprocess.run(['git','config','user.email','test@example.invalid'],cwd=self.root,check=True)
        subprocess.run(['git','config','user.name','Test'],cwd=self.root,check=True)
        subprocess.run(['git','add','.'],cwd=self.root,check=True)
        subprocess.run(['git','commit','-qm','sources'],cwd=self.root,check=True)
        files=[]
        for name in ('fixture_task.py','policy.json','source.py'):
            data=(self.root/name).read_bytes()
            blob=subprocess.check_output(['git','rev-parse',f'HEAD:{name}'],cwd=self.root,text=True).strip()
            files.append({'path':name,'git_blob_sha':blob,'sha256':sha256(data).hexdigest(),'size_bytes':len(data)})
        manifest={'schema_version':'1.0','authority_id':'test-authority','files':files,
                  'policy_path':'policy.json','policy_sha256':sha256(policy.read_bytes()).hexdigest(),
                  'candidate_specs':{},'required_artifacts':['checkpoint.json','report.json','receipts','logs'],
                  'public_fixture_development_only':True}
        (self.root/'authority.json').write_text(json.dumps(manifest,sort_keys=True))
        subprocess.run(['git','add','authority.json'],cwd=self.root,check=True)
        subprocess.run(['git','commit','-qm','authority'],cwd=self.root,check=True)
        self.authority=load_repository_authority(self.root,manifest_path='authority.json')
        self.out = self.base / 'evidence'

    def task(self, name='task', action='ok', deps=(), *args):
        return WorkTask(name, (sys.executable, 'fixture_task.py', action, *args), deps,
                        source_path='fixture_task.py')

    def run_tasks(self, tasks=None, **kwargs):
        args = dict(root=self.root, output_dir=self.out, authority=self.authority,
                    limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5))
        args.update(kwargs)
        return run_batch(tasks if tasks is not None else [self.task()], **args)

    def test_executes_real_command_and_preserves_log(self):
        r = self.run_tasks()
        self.assertTrue(r['all_succeeded'])
        self.assertEqual(r['tasks'][0]['returncode'], 0)
        self.assertIsInstance(r['tasks'][0]['pid'], int)
        self.assertEqual((self.out / 'task.log').read_text(), 'ok\n')
        self.assertTrue(verify_batch_report(r, self.out, self.authority))
        self.assertEqual(r['independent_model_agents_started'], 0)
        self.assertFalse(r['native_chatgpt_settings_changed'])
        self.assertFalse(r['research_quality_certified'])

    def test_dependency_only_runs_after_success(self):
        r = self.run_tasks([self.task('b', 'ok', ('a',), 'b'), self.task('a')])
        rows = {x['task_id']: x for x in r['tasks']}
        self.assertGreaterEqual(rows['b']['started_at'], rows['a']['finished_at'])
        self.assertTrue(r['all_succeeded'])

    def test_failure_blocks_dependents_but_not_independent_task(self):
        r = self.run_tasks([self.task('bad','fail'),
                            self.task('blocked', deps=('bad',)), self.task('other')])
        rows = {x['task_id']: x for x in r['tasks']}
        self.assertEqual(rows['bad']['status'], 'failed')
        self.assertEqual(rows['blocked']['status'], 'blocked_dependency')
        self.assertIsNone(rows['blocked']['pid'])
        self.assertEqual(rows['other']['status'], 'succeeded')
        self.assertFalse((self.out / 'blocked.log').exists())
        self.assertFalse(r['all_succeeded'])

    def test_failed_three_task_package_retains_all_seven_declared_files(self):
        r = self.run_tasks([self.task('a'), self.task('b', 'fail'), self.task('c')])
        self.assertFalse(r['all_succeeded'])
        self.assertEqual(set(r['artifact_manifest']), {
            'checkpoint.json', 'a.json', 'a.log', 'b.json', 'b.log', 'c.json', 'c.log',
        })
        self.assertTrue(all((self.out / name).is_file() for name in r['artifact_manifest']))
        self.assertTrue(verify_batch_report(r, self.out, self.authority))

    def test_timeout_terminates_hanging_command(self):
        r = self.run_tasks([self.task('task', 'sleep', (), '10')],
                           limits=WorkLimits(task_timeout_seconds=.15, batch_timeout_seconds=2))
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'timed_out')
        self.assertLess(row['duration_seconds'], 2)
        self.assertIsNotNone(row['returncode'])

    def test_batch_budget_leaves_other_jobs_unexecuted(self):
        r = self.run_tasks([self.task('a','sleep',(), '10'),self.task('b')],
                           limits=WorkLimits(parallel_commands=1,task_timeout_seconds=5,batch_timeout_seconds=.15))
        self.assertEqual([t['status'] for t in r['tasks']], ['batch_timeout','blocked_budget'])

    def test_output_limit_retains_bounded_bytes(self):
        r = self.run_tasks([self.task('task', 'output', (), '10000')],
                           limits=WorkLimits(output_limit_bytes=128))
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'output_limit')
        self.assertEqual(row['output_bytes'], 128)
        self.assertEqual((self.out / 'task.log').stat().st_size, 128)

    def test_two_real_processes_can_overlap(self):
        r = self.run_tasks([self.task('a','sleep',(), '.2'),
                            self.task('b','sleep',(), '.2')])
        a,b = r['tasks']
        self.assertNotEqual(a['pid'], b['pid'])
        self.assertLess(max(a['started_at'],b['started_at']),min(a['finished_at'],b['finished_at']))

    def test_concurrency_one_serializes(self):
        r = self.run_tasks([self.task('a'), self.task('b')], limits=WorkLimits(parallel_commands=1))
        self.assertGreaterEqual(r['tasks'][1]['started_at'],r['tasks'][0]['finished_at'])

    def test_cyclic_graph_fails_before_side_effect(self):
        with self.assertRaises(ValueError): self.run_tasks([self.task('a',deps=('b',)),self.task('b',deps=('a',))])
        self.assertFalse(self.out.exists())

    def test_unknown_dependency_fails_before_execution(self):
        with self.assertRaises(ValueError): self.run_tasks([self.task('a',deps=('missing',))])
        self.assertFalse(self.out.exists())

    def test_self_dependency_rejected(self):
        with self.assertRaises(ValueError): self.run_tasks([self.task('a',deps=('a',))])

    def test_duplicate_task_ids_rejected(self):
        with self.assertRaises(ValueError): self.run_tasks([self.task(),self.task()])

    def test_empty_batch_rejected(self):
        with self.assertRaises(ValueError): self.run_tasks([])

    def test_task_budget_rejected_before_execution(self):
        with self.assertRaises(ValueError):
            self.run_tasks([self.task('a'),self.task('b')],limits=WorkLimits(maximum_tasks=1))
        self.assertFalse(self.out.exists())

    def test_bad_limits_rejected(self):
        for kwargs in [dict(parallel_commands=0),dict(parallel_commands=999),dict(parallel_commands=True),
                       dict(task_timeout_seconds=float('nan')),dict(batch_timeout_seconds=-1),
                       dict(output_limit_bytes=0),dict(maximum_tasks=129)]:
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError): WorkLimits(**kwargs)

    def test_shell_and_nonpython_commands_rejected(self):
        with self.assertRaises(ValueError): WorkTask('x', ('sh','-c','echo bad'))
        with self.assertRaises(ValueError): WorkTask('x', 'python -c 1')

    def test_inline_or_unlisted_command_source_rejected(self):
        for task in (
            WorkTask('inline', (sys.executable, '-c', 'print(1)'), source_path='fixture_task.py'),
            WorkTask('unlisted', (sys.executable, 'unlisted.py'), source_path='unlisted.py'),
            WorkTask('mismatch', (sys.executable, 'source.py'), source_path='fixture_task.py'),
        ):
            with self.subTest(task=task.task_id), self.assertRaises(ValueError):
                self.run_tasks([task])
        self.assertFalse(self.out.exists())

    def test_unsafe_task_names_rejected(self):
        for name in ['../outside','', 'a/b','a\\b']:
            with self.subTest(name=name), self.assertRaises(ValueError): self.task(name)

    def test_unsafe_or_duplicate_artifact_paths_rejected(self):
        for paths in [('../outside',), ('/absolute',), ('same', 'same'), ['mutable']]:
            with self.subTest(paths=paths), self.assertRaises(ValueError):
                WorkTask('x', (sys.executable, 'fixture_task.py', 'ok'),
                         source_path='fixture_task.py', artifact_paths=paths)
        for tasks in [
            [self.task('a'), WorkTask('b', (sys.executable, 'fixture_task.py', 'ok'),
                                      source_path='fixture_task.py', artifact_paths=('a.log',))],
            [WorkTask('a', (sys.executable, 'fixture_task.py', 'ok'),
                      source_path='fixture_task.py', artifact_paths=('nested',)),
             WorkTask('b', (sys.executable, 'fixture_task.py', 'ok'),
                      source_path='fixture_task.py', artifact_paths=('nested/file',))],
        ]:
            with self.subTest(tasks=tasks), self.assertRaises(ValueError):
                self.run_tasks(tasks)

    def test_duplicate_dependencies_and_mutable_argv_rejected(self):
        with self.assertRaises(ValueError): self.task(deps=('a','a'))
        with self.assertRaises(ValueError): WorkTask('a', [sys.executable,'-c','print(1)'])

    def test_no_overwrite_of_old_evidence(self):
        self.out.mkdir(); (self.out / 'keep').write_text('keep')
        with self.assertRaises(FileExistsError): self.run_tasks()
        self.assertEqual((self.out / 'keep').read_text(), 'keep')

    def test_declared_source_mutation_is_detected(self):
        r = self.run_tasks([self.task(action='mutate')])
        self.assertEqual(r['tasks'][0]['status'], 'succeeded')
        self.assertFalse(r['source_snapshot_unchanged'])
        self.assertFalse(r['all_succeeded'])

    def test_source_deletion_is_detected(self):
        r = self.run_tasks([self.task(action='delete')])
        self.assertFalse(r['source_snapshot_unchanged'])

    def test_fake_revision_cannot_mint_authority(self):
        with self.assertRaises(subprocess.CalledProcessError):
            load_repository_authority(self.root,manifest_path='authority.json',revision='f'*40)

    def test_private_env_var_not_inherited(self):
        os.environ['OM_TEST_SECRET']='do-not-pass'
        self.addCleanup(os.environ.pop,'OM_TEST_SECRET',None)
        r=self.run_tasks([self.task(action='env')])
        self.assertEqual((self.out / 'task.log').read_text(),'ABSENT\n')
        self.assertTrue(r['all_succeeded'])

    def test_metadata_and_log_tampering_detected(self):
        r=self.run_tasks()
        altered=json.loads(json.dumps(r));altered['all_succeeded']=False
        self.assertFalse(verify_batch_report(altered,self.out,self.authority))
        (self.out/'task.log').write_text('edited')
        self.assertFalse(verify_batch_report(r,self.out,self.authority))

    def test_command_source_receipt_tampering_detected(self):
        r = self.run_tasks()
        altered = json.loads(json.dumps(r))
        altered['task_plan'][0]['argv'] = [sys.executable, '-c', 'print(1)']
        unsigned = dict(altered); unsigned.pop('report_sha256')
        altered['report_sha256'] = sha256(json.dumps(
            unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
        ).encode()).hexdigest()
        (self.out / 'report.json').write_text(json.dumps(
            altered, sort_keys=True, separators=(',', ':'), allow_nan=False
        ))
        self.assertFalse(verify_batch_report(altered, self.out, self.authority))

    def test_missing_log_detected(self):
        r=self.run_tasks();(self.out/'task.log').unlink()
        self.assertFalse(verify_batch_report(r,self.out,self.authority))

    def test_checkpoint_and_receipts_persisted(self):
        r=self.run_tasks()
        self.assertEqual(json.loads((self.out/'checkpoint.json').read_text())['tasks'],r['tasks'])
        self.assertEqual(json.loads((self.out/'task.json').read_text()),r['tasks'][0])
        self.assertEqual(json.loads((self.out/'report.json').read_text()),r)

    def test_successful_declared_output_is_hashed_and_verified(self):
        task = WorkTask(
            'task',
            (sys.executable, 'fixture_task.py', 'artifact', '{workbench_output}/result.json'),
            source_path='fixture_task.py',
            artifact_paths=('result.json',),
        )
        r = self.run_tasks([task])
        self.assertEqual(r['artifact_manifest']['result.json']['sha256'], sha256(b'artifact').hexdigest())
        self.assertTrue(verify_batch_report(r, self.out, self.authority))

    def test_missing_declared_output_turns_success_into_failure(self):
        task = WorkTask('task', (sys.executable, 'fixture_task.py', 'ok'),
                        source_path='fixture_task.py', artifact_paths=('missing.json',))
        r = self.run_tasks([task])
        self.assertEqual(r['tasks'][0]['status'], 'artifact_missing')
        self.assertFalse(r['all_succeeded'])
        self.assertTrue(verify_batch_report(r, self.out, self.authority))

    def test_declared_output_tampering_is_detected(self):
        task = WorkTask(
            'task', (sys.executable, 'fixture_task.py', 'artifact', '{workbench_output}/result.json'),
            source_path='fixture_task.py', artifact_paths=('result.json',),
        )
        r = self.run_tasks([task])
        (self.out / 'result.json').write_text('rewritten')
        self.assertFalse(verify_batch_report(r, self.out, self.authority))

    def test_final_package_path_is_not_visible_until_complete(self):
        from concurrent.futures import ThreadPoolExecutor
        import time
        task = self.task('task', 'sleep', (), '.2')
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(self.run_tasks, [task])
            time.sleep(.05)
            self.assertFalse(self.out.exists())
            r = future.result()
        self.assertTrue(self.out.is_dir())
        self.assertTrue(verify_batch_report(r, self.out, self.authority))

    def test_missing_receipt_or_checkpoint_fails_verification(self):
        r=self.run_tasks();(self.out/'task.json').unlink()
        self.assertFalse(verify_batch_report(r,self.out,self.authority))

    def test_checkpoint_must_remain_in_hashed_artifact_manifest(self):
        r = self.run_tasks()
        mutated = json.loads(json.dumps(r))
        mutated['artifact_manifest'].pop('checkpoint.json')
        unsigned = dict(mutated); unsigned.pop('report_sha256')
        mutated['report_sha256'] = sha256(json.dumps(
            unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
        ).encode()).hexdigest()
        (self.out / 'report.json').write_text(json.dumps(
            mutated, sort_keys=True, separators=(',', ':'), allow_nan=False
        ))
        self.assertFalse(verify_batch_report(mutated, self.out, self.authority))

    def test_current_source_reauthentication_is_mandatory(self):
        r=self.run_tasks();(self.root/'source.py').write_text('changed after run')
        self.assertFalse(verify_batch_report(r,self.out,self.authority))

    def test_child_inherited_pipe_cannot_hang_forever(self):
        r=self.run_tasks([self.task(action='child')],limits=WorkLimits(task_timeout_seconds=.2,batch_timeout_seconds=2))
        self.assertEqual(r['tasks'][0]['status'],'timed_out')
        self.assertLess(r['tasks'][0]['duration_seconds'],2)


@unittest.skipUnless(os.name == 'posix', 'POSIX process-group supervisor')
class WorkbenchCliPackageTests(unittest.TestCase):
    @staticmethod
    def _identity(path):
        data = path.read_bytes()
        return {'sha256': sha256(data).hexdigest(), 'size_bytes': len(data)}

    def _rebind(self, package, mutate):
        report_path = package / 'report.json'
        report = json.loads(report_path.read_text())
        mutate(package)
        task = next(x for x in report['tasks'] if x['task_id'] == 'numerical-example')
        for name in task['artifact_paths']:
            identity = self._identity(package / name)
            task['artifacts'][name] = identity
            report['artifact_manifest'][name] = identity
        receipt = package / 'numerical-example.json'
        receipt.write_text(json.dumps(task, indent=2, sort_keys=True) + '\n')
        report['artifact_manifest']['numerical-example.json'] = self._identity(receipt)
        checkpoint_path = package / 'checkpoint.json'
        checkpoint = json.loads(checkpoint_path.read_text())
        checkpoint['tasks'] = report['tasks']
        checkpoint_path.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + '\n')
        report['artifact_manifest']['checkpoint.json'] = self._identity(checkpoint_path)
        unsigned = dict(report); unsigned.pop('report_sha256', None)
        report['report_sha256'] = sha256(json.dumps(
            unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
        ).encode()).hexdigest()
        report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
        return report

    @staticmethod
    def _edit(path, change):
        value = json.loads(path.read_text())
        change(value)
        path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

    @staticmethod
    def _operations_repo(root, temporary, revision):
        from src.council.repository_trust import load_repository_authority
        from src.council.self_improvement import canonical, digest
        operations = Path(temporary) / 'operations'
        ledger_rel = 'research/operations/workbench/ledgers/cycle271-current.jsonl'
        pointer_rel = 'research/operations/workbench/current-ledger.json'
        readiness_rel = 'research/operations/workbench/readiness/cycle271.json'
        ledger = operations / ledger_rel
        ledger.parent.mkdir(parents=True); ledger.write_bytes(
            (root / 'research/operations/evaluation-ledger.jsonl').read_bytes())
        subprocess.run(['git', 'init', '-q'], cwd=operations, check=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.invalid'], cwd=operations, check=True)
        subprocess.run(['git', 'config', 'user.name', 'Test'], cwd=operations, check=True)
        subprocess.run(['git', 'add', '.'], cwd=operations, check=True)
        subprocess.run(['git', 'commit', '-qm', 'ledger'], cwd=operations, check=True)
        head_row = json.loads(ledger.read_text().splitlines()[-1])
        ledger_blob = subprocess.check_output(['git', 'rev-parse', f'HEAD:{ledger_rel}'], cwd=operations, text=True).strip()
        history = sorted({identity for row in [head_row] if row.get('payload', {}).get('validation_consumed')
                          for identity in row['payload'].get('validation_case_identities', ())})
        authority = load_repository_authority(root, revision=revision)
        allocation = authority.files[authority.case_allocation_path]
        source_tree = subprocess.check_output(
            ['git', 'rev-parse', f'{revision}^{{tree}}'], cwd=root, text=True).strip()
        operations_authority_rel = 'research/operations/workbench/authorities/cycle271.json'
        operations_authority = {
            'schema_version': '1.0', 'state': 'reserved', 'task_id': 'P1-W01-recovery-5',
            'reservation_id': 'cycle271-p1-w01-recovery-5', 'source_revision': revision,
            'source_tree': source_tree,
            'repository_authority': {
                'path': authority.manifest_path,
                'git_blob_sha': authority.manifest_git_blob_sha,
                'sha256': authority.manifest_sha256,
                'size_bytes': len((root / authority.manifest_path).read_bytes()),
            },
            'authorized_execution': 'cycle271-exact-head-workbench-evidence',
        }
        operations_authority_path = operations / operations_authority_rel
        operations_authority_path.parent.mkdir(parents=True, exist_ok=True)
        operations_authority_path.write_text(canonical(operations_authority) + '\n')
        subprocess.run(['git', 'add', '.'], cwd=operations, check=True)
        subprocess.run(['git', 'commit', '-qm', 'authority'], cwd=operations, check=True)
        operations_authority_blob = subprocess.check_output(
            ['git', 'rev-parse', f'HEAD:{operations_authority_rel}'],
            cwd=operations, text=True).strip()
        operations_authority_identity = {
            'path': operations_authority_rel,
            'git_blob_sha': operations_authority_blob,
            'sha256': sha256(operations_authority_path.read_bytes()).hexdigest(),
            'size_bytes': len(operations_authority_path.read_bytes()),
        }
        pointer = {
            'schema_version': '1.0', 'state': 'reserved',
            'reservation_id': 'cycle271-p1-w01-recovery-5', 'source_revision': revision,
            'ledger': {'path': ledger_rel, 'git_blob_sha': ledger_blob,
                       'sha256': sha256(ledger.read_bytes()).hexdigest(),
                       'size_bytes': len(ledger.read_bytes()), 'head': head_row['entry_sha256'],
                       'sequence': head_row['sequence']},
            'authority_sha256': operations_authority_identity['sha256'],
            'allocation_sha256': allocation.sha256,
            'workflow_sha256': authority.files['.github/workflows/cycle271-workbench-evidence.yml'].sha256,
            'history_digest': digest(history),
            'authorized_execution': 'cycle271-exact-head-workbench-evidence',
        }
        pointer_path = operations / pointer_rel; pointer_path.parent.mkdir(parents=True, exist_ok=True)
        pointer_path.write_text(canonical(pointer) + '\n')
        subprocess.run(['git', 'add', '.'], cwd=operations, check=True)
        subprocess.run(['git', 'commit', '-qm', 'pointer'], cwd=operations, check=True)
        pointer_blob = subprocess.check_output(['git', 'rev-parse', f'HEAD:{pointer_rel}'], cwd=operations, text=True).strip()
        readiness = {
            'schema_version': '1.0', 'state': 'reserved', 'task_id': 'P1-W01-recovery-5',
            'reservation_id': 'cycle271-p1-w01-recovery-5', 'source_revision': revision,
            'source_tree': source_tree,
            'authority': operations_authority_identity,
            'allocation': {'path': authority.case_allocation_path,
                           'git_blob_sha': allocation.git_blob_sha, 'sha256': allocation.sha256,
                           'size_bytes': allocation.size_bytes},
            'workflow': {'path': '.github/workflows/cycle271-workbench-evidence.yml',
                         'git_blob_sha': authority.files['.github/workflows/cycle271-workbench-evidence.yml'].git_blob_sha,
                         'sha256': authority.files['.github/workflows/cycle271-workbench-evidence.yml'].sha256,
                         'size_bytes': authority.files['.github/workflows/cycle271-workbench-evidence.yml'].size_bytes},
            'pointer': {'path': pointer_rel, 'git_blob_sha': pointer_blob,
                        'sha256': sha256(pointer_path.read_bytes()).hexdigest(),
                        'size_bytes': len(pointer_path.read_bytes())},
            'authorized_execution': 'cycle271-exact-head-workbench-evidence',
        }
        readiness_path = operations / readiness_rel; readiness_path.parent.mkdir(parents=True)
        readiness_path.write_text(canonical(readiness) + '\n')
        subprocess.run(['git', 'add', '.'], cwd=operations, check=True)
        subprocess.run(['git', 'commit', '-qm', 'readiness'], cwd=operations, check=True)
        return operations, ledger

    @classmethod
    def _command(cls, root, temporary, output, revision):
        operations, ledger = cls._operations_repo(root, temporary, revision)
        return [sys.executable, '-m', 'examples.run_workbench', '--output', str(output),
                '--source-revision', revision, '--operations-root', str(operations)], ledger

    @unittest.skip("requires authenticated remote operations reservation; exercised by exact-head workflow")
    def test_standalone_verifier_rejects_cross_artifact_contradictions(self):
        root = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
        with tempfile.TemporaryDirectory() as temporary:
            fresh = Path(temporary) / 'fresh'
            command, _ = self._command(root, temporary, fresh, revision)
            completed = subprocess.run(
                command, cwd=root, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            authority = load_repository_authority(root, revision=revision)
            valid = json.loads((fresh / 'report.json').read_text())
            self.assertTrue(verify_batch_report(valid, fresh, authority))
            mutations = {
                'run-id': lambda p: self._edit(
                    p / 'numerical/evaluation.json', lambda x: x.__setitem__('run_id', 'different-run')),
                'candidate-identity': lambda p: self._edit(
                    p / 'numerical/evaluation.json',
                    lambda x: x['candidate_identities'].__setitem__('heun-8', 'f' * 64)),
                'validation-digest': lambda p: self._edit(
                    p / 'numerical/evaluation.json', lambda x: x.__setitem__('validation_digest', 'e' * 64)),
                'authority-identity': lambda p: self._edit(
                    p / 'numerical/evaluation.json',
                    lambda x: x['repository_authority'].__setitem__('authority_id', 'different-authority')),
                'ledger-bytes': lambda p: (p / 'numerical/learning-ledger.jsonl').write_bytes(
                    (p / 'numerical/learning-ledger.jsonl').read_bytes() + b'\n'),
                'ledger-head': lambda p: self._edit(
                    p / 'numerical/ledger-head.json', lambda x: x.__setitem__('ledger_head', 'd' * 64)),
            }
            for name, mutation in mutations.items():
                trial = Path(temporary) / name
                shutil.copytree(fresh, trial)
                rebound = self._rebind(trial, mutation)
                with self.subTest(name=name):
                    self.assertFalse(verify_batch_report(rebound, trial, authority))

    @unittest.skip("requires authenticated remote operations reservation; exercised by exact-head workflow")
    def test_success_package_contains_full_evaluation_and_exact_ledger_row(self):
        root = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=root, text=True
        ).strip()
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / 'package'
            command, ledger = self._command(root, temporary, out, revision)
            completed = subprocess.run(
                command,
                cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            report = json.loads((out / 'report.json').read_text())
            evaluation = json.loads((out / 'numerical/evaluation.json').read_text())
            row = json.loads((out / 'numerical/ledger-entry.json').read_text())
            head = json.loads((out / 'numerical/ledger-head.json').read_text())
            ledger_text = (out / 'numerical/learning-ledger.jsonl').read_text()
            ledger_rows = [json.loads(line) for line in ledger_text.splitlines()]
            self.assertEqual(2, len(ledger_rows))
            self.assertEqual(ledger_rows[-1], row)
            self.assertEqual(ledger_rows[0]['entry_sha256'], row['previous_sha256'])
            self.assertEqual(2, row['sequence'])
            self.assertEqual(row['payload'], evaluation)
            self.assertEqual(row['entry_sha256'], head['ledger_head'])
            self.assertEqual(report['run_id'], evaluation['run_id'])
            self.assertEqual(report['run_id'], head['run_id'])
            self.assertTrue(evaluation['evidence_identity_authenticated'])
            self.assertEqual(evaluation['source_revision'], revision)
            self.assertEqual(evaluation['repository_authority']['source_revision'], revision)
            self.assertIn('numerical/checksum-index.json', report['artifact_manifest'])
            self.assertIn('numerical/runtime-identity.json', report['artifact_manifest'])
            self.assertEqual(ledger.read_text(), ledger_text)
            authority = load_repository_authority(root, revision=revision)
            self.assertTrue(verify_batch_report(report, out, authority))
            for name, identity in report['artifact_manifest'].items():
                data = (out / name).read_bytes()
                self.assertEqual(len(data), identity['size_bytes'])
                self.assertEqual(sha256(data).hexdigest(), identity['sha256'])

    @unittest.skip("requires authenticated remote operations reservation; exercised by exact-head workflow")
    def test_one_reserved_parent_cannot_produce_sibling_runs(self):
        root = Path(__file__).resolve().parents[1]
        revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
        with tempfile.TemporaryDirectory() as temporary:
            operations, _ = self._operations_repo(root, temporary, revision)
            # This is a local fixture checkout, not the Actions production layout.
            # Do not let a runner-level GITHUB_WORKSPACE make the fixture claim it
            # is an Actions checkout.  Production still exercises the mandatory
            # sibling proof in the exact-head workflow.
            fixture_env = os.environ.copy()
            fixture_env.pop('GITHUB_WORKSPACE', None)
            first = subprocess.run([
                sys.executable, '-m', 'examples.run_protected_evaluation',
                '--output', str(Path(temporary) / 'first'), '--source-revision', revision,
                '--operations-root', str(operations), '--run-id', 'cycle271-first',
            ], cwd=root, env=fixture_env, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(0, first.returncode, first.stdout)
            second = subprocess.run([
                sys.executable, '-m', 'examples.run_protected_evaluation',
                '--output', str(Path(temporary) / 'second'), '--source-revision', revision,
                '--operations-root', str(operations), '--run-id', 'cycle271-second',
            ], cwd=root, env=fixture_env, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertNotEqual(0, second.returncode)
            self.assertIn('operations repository must be clean', second.stdout)


if __name__=='__main__': unittest.main()
