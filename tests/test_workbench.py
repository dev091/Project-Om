import json
import os
from dataclasses import replace
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import unittest
from unittest import mock
import subprocess
from hashlib import sha256

from src.council.workbench import (
    WorkLimits, WorkTask, build_operations_diagnostic_index, build_operations_evidence_candidate, run_batch, snapshot,
    verify_batch_report,
)
from src.council.repository_trust import load_repository_authority
from tests.repository_authority_fixture import (
    complete_authority_manifest, write_exact_execution_workflow,
)


@unittest.skipUnless(os.name == 'posix', 'POSIX process-group supervisor')
class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'repo'; self.root.mkdir()
        (self.root / 'source.py').write_text('# test fixture\n')
        (self.root / 'src' / 'vishnu').mkdir(parents=True)
        (self.root / 'src' / 'vishnu' / 'package.py').write_text('VALUE = 1\n')
        (self.root / 'fixture_task.py').write_text(
            """import compileall, os, shutil, subprocess, sys, tempfile, time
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
elif action == 'cache-prefix': print(os.environ['PYTHONPYCACHEPREFIX'])
elif action == 'compile': raise SystemExit(0 if compileall.compile_file('source.py', quiet=1) else 1)
elif action == 'compile-repository-package':
    raise SystemExit(0 if compileall.compile_file('src/vishnu/package.py', quiet=1) else 1)
elif action == 'cache-delete': shutil.rmtree(os.environ['PYTHONPYCACHEPREFIX'])
elif action == 'cache-container-sibling':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); (cache.parent/'unexpected-sibling').mkdir(); time.sleep(.08)
elif action == 'cache-fill':
    Path(os.environ['PYTHONPYCACHEPREFIX'], 'large').write_bytes(b'x' * int(sys.argv[2]))
elif action == 'cache-entry-fill':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX'])
    staging=Path(tempfile.mkdtemp(prefix='project-om-entry-fill-'))
    try:
        [Path(staging, f'entry-{i}').write_bytes(b'x') for i in range(int(sys.argv[2]))]
        os.rename(staging, cache/'entries'); staging=None
    finally:
        if staging is not None: shutil.rmtree(staging, ignore_errors=True)
elif action == 'cache-limit-growth':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); target=cache/'large'
    ready,go,done=map(Path,sys.argv[2:5]); target.write_bytes(b''); ready.write_text('ready')
    deadline=time.monotonic()+1.5
    while not go.exists() and time.monotonic()<deadline: time.sleep(.001)
    if not go.exists(): raise RuntimeError('cache limit barrier was not released')
    target.write_bytes(b'x'*2048); done.write_text('done'); time.sleep(.03)
elif action == 'cache-permission':
    os.chmod(os.environ['PYTHONPYCACHEPREFIX'], 0o777)
elif action == 'cache-permission-transient':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); os.chmod(cache,0o777); time.sleep(.08); os.chmod(cache,0o700)
elif action == 'cache-replace-transient':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); moved=cache.with_name(cache.name+'.moved')
    cache.rename(moved); cache.mkdir(); time.sleep(.08); cache.rmdir(); moved.rename(cache)
elif action == 'cache-entry-transient':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); files=[cache/f'x-{i}' for i in range(int(sys.argv[2]))]
    [p.write_bytes(b'x') for p in files]; time.sleep(.08); [p.unlink() for p in files if p.exists()]
elif action == 'cache-byte-transient':
    p=Path(os.environ['PYTHONPYCACHEPREFIX'],'burst'); p.write_bytes(b'x'*int(sys.argv[2])); time.sleep(.08); p.unlink(missing_ok=True)
elif action == 'cache-symlink':
    Path(os.environ['PYTHONPYCACHEPREFIX'],'alias').symlink_to('/tmp')
elif action == 'cache-hardlink':
    cache=Path(os.environ['PYTHONPYCACHEPREFIX']); a=cache/'a'; b=cache/'b'; a.write_bytes(b'x'); os.link(a,b)
elif action == 'cache-wide-dir':
    p=Path(os.environ['PYTHONPYCACHEPREFIX'],'wide'); p.mkdir(); os.chmod(p,0o777)
elif action in {'cache-external-add', 'cache-auth-growth', 'cache-generic-growth',
               'cache-bidi-growth', 'cache-newline-growth', 'cache-substitute'}:
    cache=Path(os.environ['PYTHONPYCACHEPREFIX'])
    ready,go,done=map(Path,sys.argv[2:5])
    if action == 'cache-substitute': (cache/'victim').mkdir()
    ready.write_text('ready')
    deadline=time.monotonic()+1.5
    while not go.exists() and time.monotonic()<deadline: time.sleep(.001)
    if not go.exists(): raise RuntimeError('topology barrier was not released')
    if action == 'cache-external-add': (cache/'external').mkdir()
    elif action == 'cache-auth-growth':
        (cache/Path.cwd().as_posix().lstrip('/')/'src/vishnu').mkdir(parents=True)
    elif action == 'cache-generic-growth': (cache/'src').mkdir()
    elif action == 'cache-bidi-growth': (cache/'src\\u202e').mkdir()
    elif action == 'cache-newline-growth': (cache/'src\\nforged').mkdir()
    else: (cache/'victim').rmdir(); (cache/'attacker').mkdir()
    done.write_text('done')
    time.sleep(.03)
elif action == 'cache-replace':
    cache = Path(os.environ['PYTHONPYCACHEPREFIX'])
    moved = cache.with_name(cache.name + '.moved')
    cache.rename(moved); cache.mkdir()
elif action == 'cache-stale':
    cache = Path(os.environ['PYTHONPYCACHEPREFIX'])
    (cache / 'prepopulated-stale.pyc').write_bytes(b'stale')
elif action == 'child':
    subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(10)'])
    print('parent exit')
else: raise RuntimeError('unknown fixture action')
"""
        )
        policy = self.root / 'policy.json'; policy.write_text(json.dumps({'replay_tolerance': 1e-12}))
        workflow_path = write_exact_execution_workflow(self.root)
        subprocess.run(['git','init','-q'],cwd=self.root,check=True)
        subprocess.run(['git','config','user.email','test@example.invalid'],cwd=self.root,check=True)
        subprocess.run(['git','config','user.name','Test'],cwd=self.root,check=True)
        subprocess.run(['git','add','.'],cwd=self.root,check=True)
        subprocess.run(['git','commit','-qm','sources'],cwd=self.root,check=True)
        files=[]
        for name in ('fixture_task.py','policy.json','source.py',workflow_path):
            data=(self.root/name).read_bytes()
            blob=subprocess.check_output(['git','rev-parse',f'HEAD:{name}'],cwd=self.root,text=True).strip()
            files.append({'path':name,'git_blob_sha':blob,'sha256':sha256(data).hexdigest(),'size_bytes':len(data)})
        manifest=complete_authority_manifest(
            self.root, authority_id='test-authority', files=files,
            policy_path='policy.json', policy_sha256=sha256(policy.read_bytes()).hexdigest(),
            candidate_specs={},
            required_artifacts=['checkpoint.json','report.json','receipts','logs'],
        )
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
            'topology-transcripts/a.json', 'topology-transcripts/b.json',
            'topology-transcripts/c.json',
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
        self.assertEqual(row['process_status'], 'timed_out')

    def test_process_terminal_status_is_separate_from_cleanup_outcome(self):
        clean = self.run_tasks()["tasks"][0]
        self.assertEqual((clean["process_status"], clean["status"]),
                         ("succeeded", "succeeded"))
        self.out = self.base / "terminal-cleanup-separation"
        unsafe = self.run_tasks([self.task(action="cache-permission")])["tasks"][0]
        self.assertIn(unsafe["process_status"], {"succeeded", "failed"})
        self.assertEqual(unsafe["status"], "cleanup_failed")
        self.assertEqual(unsafe["python_cache"]["cleanup"]["result"],
                         "identity_changed")
        from src.council.workbench import _verify_cache_receipt
        with self.assertRaises(TypeError):
            _verify_cache_receipt(
                clean["python_cache"], clean["status"], clean["task_id"],
                clean["process_status"],
            )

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

    def test_three_task_cache_lifecycles_overlap_without_shared_parent_nlink_failure(self):
        r = self.run_tasks([
            self.task('a', 'sleep', (), '.2'),
            self.task('b', 'sleep', (), '.2'),
            self.task('c', 'sleep', (), '.2'),
        ], limits=WorkLimits(parallel_commands=3, task_timeout_seconds=2,
                             batch_timeout_seconds=5))
        self.assertTrue(r['all_succeeded'])
        self.assertTrue(all(row['status'] == 'succeeded' for row in r['tasks']))
        self.assertLess(max(row['started_at'] for row in r['tasks']),
                        min(row['finished_at'] for row in r['tasks']))
        self.assertTrue(all(row['python_cache']['cleanup']['causes'] == []
                            for row in r['tasks']))
        self.assertTrue(verify_batch_report(r, self.out, self.authority))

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


    def test_compileall_cache_is_external_bounded_and_checkout_stays_clean(self):
        r = self.run_tasks([self.task(action='compile')])
        cache = r['tasks'][0]['python_cache']
        self.assertTrue(r['all_succeeded'])
        self.assertTrue(cache['external_to_checkout'])
        self.assertTrue(cache['cleanup']['cleaned'])
        self.assertGreater(cache['observed']['entries'], 0)
        self.assertRegex(cache['instance_id'], r'^[0-9a-f]{32}$')
        self.assertRegex(cache['path_sha256'], r'^[0-9a-f]{64}$')
        self.assertEqual(cache['initial']['cache']['mode'], 0o700)
        self.assertIsNone(cache['final']['cache'])
        self.assertEqual(
            subprocess.check_output(['git', 'status', '--porcelain=v1', '-z'], cwd=self.root), b''
        )

    def test_caller_python_cache_prefix_aliases_are_ignored(self):
        alias_target = self.base / 'attacker-cache'; alias_target.mkdir()
        alias = self.base / 'cache-alias'; alias.symlink_to(alias_target, target_is_directory=True)
        for index, supplied in enumerate((str(alias), '../traversal', 'relative/cache')):
            with self.subTest(supplied=supplied):
                os.environ['PYTHONPYCACHEPREFIX'] = supplied
                self.addCleanup(os.environ.pop, 'PYTHONPYCACHEPREFIX', None)
                self.out = self.base / f'evidence-{index}'
                r = self.run_tasks([self.task(action='cache-prefix')])
                actual = Path((self.out / 'task.log').read_text().strip())
                self.assertNotEqual(str(actual), supplied)
                self.assertIn(Path('/tmp'), actual.parents)
                self.assertFalse(actual.exists())
                self.assertTrue(r['tasks'][0]['python_cache']['cleanup']['cleaned'])

    def test_task_cache_is_fresh_for_prepopulated_stale_and_concurrent_tasks(self):
        r = self.run_tasks([
            self.task('a', 'cache-stale'), self.task('b', 'cache-prefix')
        ])
        rows = {row['task_id']: row for row in r['tasks']}
        self.assertNotEqual(rows['a']['python_cache']['instance_id'],
                            rows['b']['python_cache']['instance_id'])
        self.assertNotEqual(rows['a']['python_cache']['path_sha256'],
                            rows['b']['python_cache']['path_sha256'])
        self.assertGreater(rows['a']['python_cache']['observed']['entries'], 0)
        self.assertTrue(all(row['python_cache']['cleanup']['cleaned'] for row in r['tasks']))

    def test_permission_mutation_fails_closed_with_bounded_receipt(self):
        r = self.run_tasks([self.task(action='cache-permission')])
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'cleanup_failed')
        self.assertEqual(row['python_cache']['cleanup']['result'], 'identity_changed')
        self.assertIsInstance(row['python_cache']['observed']['entries'], int)
        self.assertFalse(r['all_succeeded'])

    def test_inode_replacement_does_not_leak_original(self):
        r = self.run_tasks([self.task(action='cache-replace')])
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'cleanup_failed')
        self.assertEqual(row['python_cache']['cleanup']['residual_state'], 'none')
        self.assertIsNone(row['python_cache']['final']['container'])
        removed = [
            event for event in row['python_cache']['descriptor_events']
            if event['action'] == 'child_removed'
            and event['detail'].get('object') == 'cache'
        ]
        self.assertEqual(len(removed), 1)
        cache_name = 'cache-' + row['python_cache']['cache_nonce']
        self.assertEqual(removed[0]['child_name'], cache_name)
        self.assertEqual(removed[0]['detail']['located_child_name'], cache_name + '.moved')
        self.assertIn('identity_changed', row['python_cache']['cleanup']['causes'])
        self.assertFalse(r['all_succeeded'])

    def test_cache_byte_and_entry_limits_fail_closed_with_observed_counts(self):
        cases = (
            (self.task('bytes', 'cache-fill', (), '2048'),
             WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                        python_cache_max_bytes=1024), 'bytes'),
            (self.task('entries', 'cache-entry-fill', (), '4'),
             WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                        python_cache_max_entries=2), 'entries'),
        )
        for index, (task, limits, field) in enumerate(cases):
            with self.subTest(field=field):
                self.out = self.base / f'overflow-{index}'
                r = self.run_tasks([task], limits=limits)
                row = r['tasks'][0]
                self.assertEqual(row['status'], 'cache_limit')
                self.assertGreater(row['python_cache']['observed'][field],
                                   row['python_cache']['limits']['maximum_' + field])
                self.assertFalse(r['all_succeeded'])

    def test_retry_discovered_cache_limit_commits_observed_counts_before_receipt(self):
        """A resource breach found only by the stable retry remains evidenced."""
        import time
        real_scandir = os.scandir
        control = self.base / 'retry-limit-barrier'; control.mkdir()
        ready, go, done = (control / name for name in ('ready', 'go', 'done'))
        root_scans = {'count': 0}

        class BarrierScan:
            def __init__(self, target):
                self.target = target
                self.inner = real_scandir(target)
                self.release = False
                if isinstance(target, int) and ready.exists():
                    try:
                        name = os.readlink(f'/proc/self/fd/{target}')
                    except OSError:
                        name = ''
                    if '.project-om-cachebox-' in name and '/cache-' in name:
                        root_scans['count'] += 1
                        self.release = root_scans['count'] == 2

            def __enter__(self):
                self.inner.__enter__()
                if self.release:
                    go.write_text('go')
                    deadline = time.monotonic() + 1.0
                    while not done.exists() and time.monotonic() < deadline:
                        time.sleep(.001)
                    if not done.exists():
                        raise RuntimeError('deterministic cache limit barrier timed out')
                return self

            def __iter__(self):
                return iter(self.inner)

            def __exit__(self, *args):
                return self.inner.__exit__(*args)

        self.out = self.base / 'retry-limit-evidence'
        limits = WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                            python_cache_max_bytes=1024)
        with mock.patch('src.council.workbench.os.scandir', BarrierScan):
            report = self.run_tasks([
                self.task('retry-limit', 'cache-limit-growth', (),
                          str(ready), str(go), str(done))
            ], limits=limits)
        row = report['tasks'][0]
        self.assertTrue(done.exists())
        self.assertEqual(row['status'], 'cache_limit')
        self.assertEqual(row['python_cache']['monitor']['violation'], 'byte_limit')
        self.assertGreater(row['python_cache']['observed']['bytes'], 1024)
        event = next(item for item in row['python_cache']['descriptor_events']
                     if item['action'] == 'monitor_violation')
        self.assertGreater(event['detail']['observed']['bytes'], 1024)
        self.assertTrue(verify_batch_report(report, self.out, self.authority))

    def test_cache_cleanup_interruption_is_bounded_by_independent_deadline(self):
        r = self.run_tasks(
            [self.task(action='cache-stale')],
            limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                              python_cache_cleanup_timeout_seconds=.05),
        )
        cache = r['tasks'][0]['python_cache']
        self.assertLess(cache['cleanup']['duration_seconds'], 1)
        self.assertGreater(cache['observed']['queries'], 0)

    def test_semantic_cache_receipt_rejects_negative_impossible_and_rehashed_claims(self):
        from src.council.workbench import _verify_cache_receipt
        r = self.run_tasks()
        original = r['tasks'][0]['python_cache']
        for mutate in (
            lambda row: row['observed'].__setitem__('entries', -1),
            lambda row: row['cleanup'].__setitem__('cleaned', False),
            lambda row: row['final'].__setitem__('cache', row['initial']['cache']),
            lambda row: row['cleanup'].__setitem__('result', 'resource_limit'),
        ):
            forged = json.loads(json.dumps(original))
            mutate(forged)
            unsigned = dict(forged); unsigned.pop('receipt_sha256')
            forged['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
            ).encode()).hexdigest()
            self.assertFalse(_verify_cache_receipt(
                forged, 'succeeded', 'task', 'succeeded',
                self.authority))

    def test_runtime_monitor_detects_transient_mutate_restore_and_peaks(self):
        cases = (
            ('permission', self.task('permission','cache-permission-transient')),
            ('inode', self.task('inode','cache-replace-transient')),
            ('entries', self.task('entries','cache-entry-transient',(), '8')),
            ('bytes', self.task('bytes','cache-byte-transient',(), '4096')),
        )
        for index,(name,task) in enumerate(cases):
            with self.subTest(name=name):
                self.out=self.base/f'transient-{index}'
                limits=WorkLimits(task_timeout_seconds=2,batch_timeout_seconds=5,
                    python_cache_max_entries=2 if name=='entries' else 4096,
                    python_cache_max_bytes=1024 if name=='bytes' else 67108864,
                    python_cache_monitor_interval_seconds=.005)
                row=self.run_tasks([task],limits=limits)['tasks'][0]
                self.assertNotEqual(row['status'],'succeeded')
                self.assertIsNotNone(row['python_cache']['monitor']['violation'])
                self.assertGreater(row['python_cache']['monitor']['samples'],0)

    def test_unsafe_residual_types_fail_closed_with_bounded_cleanup(self):
        for index,action in enumerate(('cache-symlink','cache-hardlink','cache-wide-dir')):
            with self.subTest(action=action):
                self.out=self.base/f'unsafe-{index}'
                row=self.run_tasks([self.task('unsafe',action)])['tasks'][0]
                cache=row['python_cache']
                self.assertEqual(row['status'],'cleanup_failed')
                self.assertIsNotNone(cache['monitor']['violation'])
                self.assertEqual(cache['cleanup']['result'],'unsafe_entry')
                self.assertTrue(cache['cleanup']['cleaned'])
                self.assertEqual(cache['cleanup']['residual_state'],'none')
                self.assertIsNone(cache['final']['container'])
                self.assertIsNone(cache['final']['cache'])

    def test_semantic_receipt_rejects_cycle233_cross_field_tamper(self):
        from src.council.workbench import _verify_cache_receipt
        original=self.run_tasks()['tasks'][0]['python_cache']
        mutations=(
            lambda row: row['cleanup'].__setitem__('attempted',False),
            lambda row: row['cleanup'].__setitem__('duration_seconds',
                row['limits']['cleanup_timeout_seconds']+1),
            lambda row: row.__setitem__('path_sha256','f'*64),
            lambda row: row['final'].__setitem__('parent',
                {key:0 for key in ('dev','ino','uid','gid','mode','nlink')}),
        )
        for mutate in mutations:
            forged=json.loads(json.dumps(original)); mutate(forged)
            unsigned=dict(forged); unsigned.pop('receipt_sha256')
            forged['receipt_sha256']=sha256(json.dumps(unsigned,sort_keys=True,
                separators=(',',':'),allow_nan=False).encode()).hexdigest()
            self.assertFalse(_verify_cache_receipt(
                forged, 'succeeded', 'task', 'succeeded',
                self.authority))

    def test_legitimate_owned_cache_removal_advances_container_nlink_once(self):
        from src.council.workbench import _owned_child_nlink_transition
        self.assertTrue(_owned_child_nlink_transition(3,2))
        self.assertTrue(_owned_child_nlink_transition(2,2))
        for before,after in ((3,3),(3,1),(2,3),(1,1)):
            with self.subTest(before=before,after=after):
                self.assertFalse(_owned_child_nlink_transition(before,after))
        row=self.run_tasks()['tasks'][0]
        cache=row['python_cache']
        self.assertEqual(row['status'],'succeeded')
        self.assertIn(cache['initial']['container']['nlink'],(2,3))
        self.assertIsNone(cache['final']['container'])
        self.assertEqual(cache['cleanup']['result'],'clean')
        self.assertTrue(cache['cleanup']['cleaned'])

    def test_unexpected_container_nlink_change_fails_closed(self):
        row=self.run_tasks([self.task(action='cache-container-sibling')],
            limits=WorkLimits(task_timeout_seconds=2,batch_timeout_seconds=5,
                python_cache_monitor_interval_seconds=.005))['tasks'][0]
        self.assertEqual(row['status'],'cleanup_failed')
        self.assertEqual(row['python_cache']['monitor']['violation'],
                         'container_nlink_changed')
        self.assertFalse(row.get('status') == 'succeeded')

    def test_partial_cache_creation_rolls_back_owned_container(self):
        import src.council.workbench as workbench
        real_mkdir=workbench.os.mkdir
        before=set(Path('/tmp').glob('.project-om-cachebox-*'))
        cases=('container','cache')
        for index,stage in enumerate(cases):
            with self.subTest(stage=stage):
                self.out=self.base/f'creation-{index}'
                def fail_selected(path,*args,**kwargs):
                    name=os.fspath(path)
                    selected=(stage=='container' and name.startswith('.project-om-cachebox-')
                              or stage=='cache' and name.startswith('cache-'))
                    if selected and kwargs.get('dir_fd') is not None:
                        raise OSError('injected cache creation failure')
                    return real_mkdir(path,*args,**kwargs)
                with mock.patch.object(workbench.os,'mkdir',side_effect=fail_selected):
                    row=self.run_tasks()['tasks'][0]
                after=set(Path('/tmp').glob('.project-om-cachebox-*'))
                self.assertEqual(before,after)
                self.assertEqual(row['python_cache']['cleanup']['result'],'creation_failed')
                self.assertTrue(row['python_cache']['cleanup']['attempted'])
                self.assertEqual(row['python_cache']['cleanup']['residual_state'],'none')

    def test_failed_task_cache_receipt_truth_table_and_rehashed_attacks(self):
        from src.council.workbench import _verify_cache_receipt

        def run_one(label, task=None, limits=None):
            self.out = self.base / f'truth-{label}'
            kwargs = {} if limits is None else {'limits': limits}
            return self.run_tasks([task or self.task()], **kwargs)['tasks'][0]

        success = run_one('success')
        command_failure = run_one('command-failure', self.task(action='fail'))
        identity = run_one('identity', self.task(action='cache-permission'))
        unsafe = run_one('unsafe', self.task(action='cache-wide-dir'))
        resource = run_one(
            'resource', self.task('resource', 'cache-fill', (), '2048'),
            WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                       python_cache_max_bytes=1024),
        )

        import src.council.workbench as workbench
        real_mkdir = workbench.os.mkdir
        self.out = self.base / 'truth-creation'
        def fail_cache_creation(path, *args, **kwargs):
            if (os.fspath(path).startswith('cache-')
                    and kwargs.get('dir_fd') is not None):
                raise OSError('injected cache-only creation failure')
            return real_mkdir(path, *args, **kwargs)
        with mock.patch.object(workbench.os, 'mkdir', side_effect=fail_cache_creation):
            creation = self.run_tasks()['tasks'][0]

        allowed = (
            success, command_failure, identity, unsafe, resource, creation,
        )
        for row in allowed:
            with self.subTest(allowed=(row['status'],
                                       row['python_cache']['cleanup']['result'])):
                self.assertTrue(_verify_cache_receipt(
                    row['python_cache'], row['status'], row['task_id'],
                    row['process_status'], self.authority))
        self.assertEqual((success['status'], success['python_cache']['cleanup']['result']),
                         ('succeeded', 'clean'))
        self.assertEqual((command_failure['status'],
                          command_failure['python_cache']['cleanup']['result']),
                         ('failed', 'clean'))
        self.assertEqual((identity['status'], identity['python_cache']['cleanup']['result']),
                         ('cleanup_failed', 'identity_changed'))
        self.assertEqual((unsafe['status'], unsafe['python_cache']['cleanup']['result']),
                         ('cleanup_failed', 'unsafe_entry'))
        self.assertEqual((resource['status'], resource['python_cache']['cleanup']['result']),
                         ('cache_limit', 'resource_limit'))
        self.assertEqual((creation['status'], creation['python_cache']['cleanup']['result']),
                         ('failed', 'creation_failed'))

        def forged(row, mutate):
            cache = json.loads(json.dumps(row['python_cache']))
            mutate(cache)
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
            ).encode()).hexdigest()
            return cache

        attacks = (
            (identity, 'succeeded', lambda cache: None),
            (unsafe, 'succeeded', lambda cache: None),
            (resource, 'succeeded', lambda cache: None),
            (success, 'cleanup_failed',
             lambda cache: cache['cleanup'].__setitem__('result', 'identity_changed')),
            (identity, 'cleanup_failed',
             lambda cache: cache['cleanup'].__setitem__('result', 'clean')),
            (identity, 'cleanup_failed',
             lambda cache: cache['monitor'].__setitem__('violation', 'unsafe_type')),
            (unsafe, 'cleanup_failed',
             lambda cache: cache['cleanup'].__setitem__('residual_state', 'none')
             if not cache['cleanup']['cleaned'] else
             cache['cleanup'].__setitem__('cleaned', False)),
            (resource, 'cache_limit',
             lambda cache: (
                 cache['monitor'].__setitem__('violation', None),
                 cache['observed'].__setitem__('entries', 0),
                 cache['observed'].__setitem__('bytes', 0),
                 cache['observed'].__setitem__('queries', 0),
                 cache['observed'].__setitem__('maximum_depth', 0),
             )),
            (creation, 'failed',
             lambda cache: cache['monitor'].__setitem__('samples', 1)),
            (command_failure, 'failed',
             lambda cache: cache['cleanup'].__setitem__('cleaned', False)),
        )
        for row, status, mutate in attacks:
            cache = forged(row, mutate)
            with self.subTest(forbidden=(status, cache['cleanup']['result'],
                                         cache['cleanup']['cleaned'],
                                         cache['cleanup']['residual_state'],
                                         cache['monitor']['violation'])):
                self.assertFalse(_verify_cache_receipt(
                    cache, status, row['task_id'], row['process_status'],
                    self.authority))

    def test_descriptor_cleanup_causes_bind_result_status_and_rehashed_mutations(self):
        from src.council.workbench import _verify_cache_receipt

        def run_one(label, task, limits=None):
            self.out = self.base / ('cause-' + label)
            kwargs = {} if limits is None else {'limits': limits}
            return self.run_tasks([task], **kwargs)['tasks'][0]

        clean = run_one('clean', self.task())
        identity = run_one('identity', self.task(action='cache-permission'))
        unsafe = run_one('unsafe', self.task(action='cache-wide-dir'))
        sibling = run_one('sibling', self.task(action='cache-container-sibling'))
        resource = run_one(
            'resource', self.task('resource', 'cache-fill', (), '2048'),
            WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                       python_cache_max_bytes=1024),
        )
        self.assertEqual(clean['python_cache']['cleanup']['causes'], [])
        self.assertIn('identity_changed', identity['python_cache']['cleanup']['causes'])
        self.assertIn('unsafe_entry', unsafe['python_cache']['cleanup']['causes'])
        self.assertIn('unexpected_child', sibling['python_cache']['cleanup']['causes'])
        self.assertIn('resource_limit', resource['python_cache']['cleanup']['causes'])

        def rehash(cache):
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
            ).encode()).hexdigest()

        attacks = []
        for row in (identity, unsafe, sibling, resource):
            forged = json.loads(json.dumps(row['python_cache']))
            forged['cleanup']['result'] = 'clean'
            rehash(forged)
            attacks.append((forged, row['status'], row['task_id']))
            forged = json.loads(json.dumps(row['python_cache']))
            forged['cleanup']['causes'] = []
            rehash(forged)
            attacks.append((forged, row['status'], row['task_id']))
            attacks.append((row['python_cache'], 'succeeded', row['task_id']))
        forged = json.loads(json.dumps(clean['python_cache']))
        forged['cleanup']['causes'] = ['identity_changed']
        rehash(forged)
        attacks.append((forged, clean['status'], clean['task_id']))
        for cache, status, task_id in attacks:
            with self.subTest(status=status, result=cache['cleanup']['result'],
                              causes=cache['cleanup']['causes']):
                self.assertFalse(_verify_cache_receipt(
                    cache, status, task_id, status,
                    self.authority))

    def test_closed_cleanup_causality_rejects_rehashed_cross_field_attacks(self):
        """Every public failure class must retain its independent causal evidence."""
        from src.council.workbench import _verify_cache_receipt

        def run_one(label, task, limits=None):
            self.out = self.base / ('closed-' + label)
            kwargs = {} if limits is None else {'limits': limits}
            return self.run_tasks([task], **kwargs)['tasks'][0]

        identity = run_one('identity', self.task(action='cache-permission'))
        unsafe = run_one('unsafe', self.task(action='cache-wide-dir'))
        resource = run_one(
            'resource', self.task('resource', 'cache-fill', (), '2048'),
            WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                       python_cache_max_bytes=1024),
        )
        clean = run_one('clean', self.task())

        def forged(row, mutate):
            cache = json.loads(json.dumps(row['python_cache']))
            mutate(cache)
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
            ).encode()).hexdigest()
            return cache

        attacks = (
            # missing / extra / substituted cause claims
            (identity, identity['status'],
             lambda cache: cache['cleanup'].__setitem__('causes', [])),
            (identity, identity['status'],
             lambda cache: cache['cleanup'].__setitem__(
                 'causes', sorted(cache['cleanup']['causes'] + ['unsafe_entry']))),
            (unsafe, unsafe['status'],
             lambda cache: cache['cleanup'].__setitem__('causes', ['identity_changed'])),
            # status and result substitutions
            (identity, 'succeeded', lambda cache: None),
            (unsafe, unsafe['status'],
             lambda cache: cache['cleanup'].__setitem__('result', 'identity_changed')),
            # residual and cleanup contradictions
            (identity, identity['status'], lambda cache: (
                cache['cleanup'].__setitem__('cleaned', False),
                cache['cleanup'].__setitem__('residual_state', 'present'),
                cache['cleanup'].__setitem__(
                    'causes', sorted(cache['cleanup']['causes'] + ['residual_present'])),
            )),
            (resource, resource['status'],
             lambda cache: cache['cleanup'].__setitem__('residual_state', 'none')),
            # monitor and measured-counter evidence cannot be erased or swapped.
            (identity, identity['status'],
             lambda cache: cache['monitor'].__setitem__('violation', None)),
            (unsafe, unsafe['status'],
             lambda cache: cache['monitor'].__setitem__('violation', 'byte_limit')),
            (resource, resource['status'], lambda cache: (
                cache['monitor'].__setitem__('violation', None),
                cache['observed'].__setitem__('entries', 0),
                cache['observed'].__setitem__('bytes', 0),
                cache['observed'].__setitem__('queries', 0),
                cache['observed'].__setitem__('maximum_depth', 0),
            )),
            # success cannot carry any failure evidence.
            (clean, clean['status'], lambda cache: (
                cache['cleanup'].__setitem__('causes', ['identity_changed']),
                cache['cleanup'].__setitem__('result', 'identity_changed'),
            )),
        )
        for row, status, mutate in attacks:
            cache = forged(row, mutate)
            with self.subTest(status=status, result=cache['cleanup']['result'],
                              causes=cache['cleanup']['causes'],
                              monitor=cache['monitor']['violation']):
                self.assertFalse(_verify_cache_receipt(
                    cache, status, row['task_id'], row['process_status'],
                    self.authority))

    def test_cycle238_generated_receipt_false_accepts_are_closed(self):
        """Re-hashing cannot manufacture causes, counters, descriptors or cleanup state."""
        from src.council.workbench import _verify_cache_receipt

        def run_one(label, task, limits=None):
            self.out = self.base / ('event-ledger-' + label)
            kwargs = {} if limits is None else {'limits': limits}
            return self.run_tasks([task], **kwargs)['tasks'][0]

        clean = run_one('clean', self.task())
        failed = run_one('failed', self.task(action='fail'))
        identity = run_one('identity', self.task(action='cache-permission'))
        unsafe = run_one('unsafe', self.task(action='cache-wide-dir'))
        resource = run_one(
            'resource', self.task('resource', 'cache-fill', (), '2048'),
            WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5,
                       python_cache_max_bytes=1024),
        )

        def forged(row, mutate):
            cache = json.loads(json.dumps(row['python_cache']))
            mutate(cache)
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False
            ).encode()).hexdigest()
            return cache

        attacks = (
            # Seven Safety false accepts from Cycle 238.
            (identity, identity['status'], lambda c: c['cleanup'].__setitem__(
                'causes', sorted(set(c['cleanup']['causes'] + ['unexpected_child'])))),
            (unsafe, unsafe['status'], lambda c: c['cleanup'].__setitem__(
                'causes', sorted(set(c['cleanup']['causes'] + ['unexpected_child'])))),
            (resource, resource['status'], lambda c: c['observed'].__setitem__(
                'bytes', c['limits']['maximum_bytes'] + 999)),
            (failed, failed['status'], lambda c: c['observed'].__setitem__(
                'bytes', c['limits']['maximum_bytes'] + 1)),
            (failed, failed['status'], lambda c: c['monitor'].__setitem__('samples', 0)),
            (clean, 'failed', lambda c: (
                c['creation'].update(stage='cache_mkdir', completed=False,
                                     failure_stage='cache_mkdir'),
                c['cleanup'].update(result='creation_failed',
                                    causes=['creation_failed']),
            )),
            (identity, identity['status'], lambda c: c['initial'].__setitem__(
                'cache', {key: 0 for key in ('dev','ino','uid','gid','mode','nlink')})),
            # Three independent Metrology impossible attempted=false receipts.
            (identity, identity['status'],
             lambda c: c['cleanup'].__setitem__('attempted', False)),
            (unsafe, unsafe['status'],
             lambda c: c['cleanup'].__setitem__('attempted', False)),
            (resource, resource['status'],
             lambda c: c['cleanup'].__setitem__('attempted', False)),
        )
        for index, (row, status, mutate) in enumerate(attacks):
            with self.subTest(attack=index):
                self.assertFalse(_verify_cache_receipt(
                    forged(row, mutate), status, row['task_id'],
                    row['process_status'], self.authority))

    def test_descriptor_event_chain_and_raw_task_evidence_are_bound(self):
        from src.council.workbench import _verify_cache_receipt
        evidence = self.base / 'raw-cache-evidence'
        evidence.mkdir(mode=0o700)
        self.out = self.base / 'raw-evidence-run'
        with mock.patch.dict(os.environ, {
            'PROJECT_OM_RAW_TASK_CACHE_EVIDENCE': str(evidence)
        }):
            report = self.run_tasks([
                self.task('one', 'ok'), self.task('two', 'fail')
            ], limits=WorkLimits(parallel_commands=2))
        files = sorted(evidence.iterdir())
        self.assertEqual(len(files), 6)
        receipts = [p for p in files if p.name.endswith('.receipt.json')]
        events = [p for p in files if p.name.endswith('.events.json')]
        transcripts = [p for p in files if p.name.endswith('.transcript.json')]
        self.assertEqual((len(receipts), len(events), len(transcripts)), (2, 2, 2))
        for path in receipts:
            raw = json.loads(path.read_text())
            cache = raw['python_cache']
            self.assertTrue(_verify_cache_receipt(
                cache, raw['task_status'], raw['task_id'],
                raw['process_status'], self.authority))
            previous = '0' * 64
            for sequence, event in enumerate(cache['descriptor_events']):
                self.assertEqual(event['sequence'], sequence)
                self.assertEqual(event['previous_sha256'], previous)
                unsigned = dict(event); supplied = unsigned.pop('event_sha256')
                previous = sha256(json.dumps(
                    unsigned, sort_keys=True, separators=(',', ':'),
                    allow_nan=False
                ).encode()).hexdigest()
                self.assertEqual(supplied, previous)
        self.assertEqual(
            {task['status'] for task in report['tasks']}, {'succeeded', 'failed'})


    def test_repository_directory_binding_is_tree_backed_and_rehash_resistant(self):
        from src.council.workbench import (
            _repository_directory_binding, _repository_directory_binding_matches,
            _repository_directory_identity_sha256, _verify_cache_receipt,
        )
        expected = _repository_directory_binding(self.authority)
        self.assertIn('src/vishnu', expected['directories'])
        self.assertIn('src/vishnu/package.py', expected['paths'])
        self.assertEqual(expected['path_count'], len(expected['paths']))
        self.assertEqual(expected['checkout_path'], str(self.root.resolve()))
        self.assertEqual(expected['source_revision'], self.authority.source_revision)
        self.out = self.base / 'repository-package-compile'
        report = self.run_tasks([self.task(action='compile-repository-package')])
        row = report['tasks'][0]
        self.assertEqual((row['process_status'], row['status']),
                         ('succeeded', 'succeeded'))
        self.assertEqual(report['repository_directory_binding'], expected)
        self.assertEqual(row['python_cache']['repository_directory_binding'], expected)
        topology = [
            event for event in row['python_cache']['descriptor_events']
            if event['action'] == 'topology_observation'
        ]
        self.assertGreaterEqual(len(topology), 2)
        self.assertTrue(all(
            event['detail']['repository_directory_binding_sha256']
            == expected['binding_sha256'] for event in topology
        ))
        self.assertTrue(_verify_cache_receipt(
            row['python_cache'], row['status'], row['task_id'],
            row['process_status'], self.authority,
        ))

        # The same immutable revision/tree/inventory must verify from another
        # checkout even though the absolute diagnostic locator is necessarily
        # different.  This is the Cycle 265 positive control for the Cycle 264
        # cross-worktree rejection.
        alternate_root = self.base / 'equivalent-worktree'
        subprocess.run([
            'git', '-C', str(self.root), 'worktree', 'add', '--detach',
            str(alternate_root), self.authority.source_revision,
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(lambda: subprocess.run([
            'git', '-C', str(self.root), 'worktree', 'remove', '--force',
            str(alternate_root),
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE))
        alternate_authority = replace(self.authority, root=alternate_root)
        alternate = _repository_directory_binding(alternate_authority)
        self.assertNotEqual(expected['checkout_path'], alternate['checkout_path'])
        self.assertEqual(expected['binding_sha256'], alternate['binding_sha256'])
        self.assertEqual(
            expected['binding_sha256'],
            _repository_directory_identity_sha256(expected),
        )
        self.assertTrue(_repository_directory_binding_matches(expected, alternate))
        self.assertTrue(_verify_cache_receipt(
            row['python_cache'], row['status'], row['task_id'],
            row['process_status'], alternate_authority,
        ))

        def rehash(cache):
            cache['repository_directory_binding']['binding_sha256'] = (
                _repository_directory_identity_sha256(
                    cache['repository_directory_binding']
                )
            )
            unsigned_cache = dict(cache)
            unsigned_cache.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned_cache, sort_keys=True, separators=(',', ':'),
                allow_nan=False,
            ).encode()).hexdigest()

        attacks = (
            lambda b: b['directories'].append('external'),
            lambda b: b['directories'].reverse(),
            lambda b: b['directories'].pop(),
            lambda b: b['paths'].append('external/forged.py'),
            lambda b: b['paths'].reverse(),
            lambda b: b.__setitem__('source_revision', 'f' * 40),
            lambda b: b.__setitem__('source_tree_sha', 'e' * 40),
            lambda b: b.__setitem__('checkout_path', 'relative/substituted-checkout'),
            lambda b: b.__setitem__('checkout_path', '/tmp/substituted\u202epath'),
        )
        for index, attack in enumerate(attacks):
            cache = json.loads(json.dumps(row['python_cache']))
            attack(cache['repository_directory_binding'])
            rehash(cache)
            with self.subTest(attack=index):
                self.assertFalse(_verify_cache_receipt(
                    cache, row['status'], row['task_id'],
                    row['process_status'], self.authority,
                ))

        # Keep the Cycle 264 task-eligibility attack matrix inside this existing
        # focused target so the repository contract remains exactly 27 targets.
        self.out = self.base / 'cycle264-folded-evidence'
        self._assert_cycle264_repository_task_eligibility_separates_zero_pair_execution()

    def test_cycle246_generic_and_control_character_growth_fail_closed(self):
        from src.council.workbench import (
            _canonical_relative_path, _repository_directory_identity_sha256,
            _verify_cache_receipt,
        )
        row = self._run_real_topology_race('cache-generic-growth')
        self.assertEqual(row['status'], 'cleanup_failed')
        self.assertNotEqual(row['python_cache']['cleanup']['result'], 'clean')
        for forged_path in ('src/\u202ealias', 'src/line\nbreak'):
            with self.subTest(forged_path=repr(forged_path)):
                self.assertFalse(_canonical_relative_path(forged_path))
                cache = json.loads(json.dumps(row['python_cache']))
                cache['repository_directory_binding']['directories'].append(forged_path)
                cache['repository_directory_binding']['binding_sha256'] = (
                    _repository_directory_identity_sha256(
                        cache['repository_directory_binding']
                    )
                )
                unsigned_cache = dict(cache); unsigned_cache.pop('receipt_sha256', None)
                cache['receipt_sha256'] = sha256(json.dumps(
                    unsigned_cache, sort_keys=True, separators=(',', ':'),
                    allow_nan=False,
                ).encode()).hexdigest()
                self.assertFalse(_verify_cache_receipt(
                    cache, row['status'], row['task_id'], row['process_status'],
                    self.authority,
                ))

    def test_cycle246_rehashed_topology_relabel_to_non_repository_path_rejects(self):
        from src.council.workbench import _topology_sample_id, _verify_cache_receipt
        row = self._run_real_topology_race('cache-auth-growth')
        self.assertEqual(row['status'], 'succeeded')
        cache = json.loads(json.dumps(row['python_cache']))
        topology = [
            event for event in cache['descriptor_events']
            if event['action'] == 'topology_observation'
        ]
        self.assertGreaterEqual(len(topology), 2)
        forged_path = 'cache-alias/not-a-repository-location'
        for event in topology[:2]:
            detail = event['detail']
            detail['cache_relative_path'] = forged_path
            detail['path_sha256'] = sha256(forged_path.encode()).hexdigest()
            detail['repository_relation'] = 'outside_repository'
            detail['repository_relative_path'] = None
            detail['sample_id'] = _topology_sample_id(
                cache['task_id_sha256'], detail,
                event['child_before'], event['child_after'],
            )
        previous = '0' * 64
        for sequence, event in enumerate(cache['descriptor_events']):
            event['sequence'] = sequence
            event['previous_sha256'] = previous
            unsigned = dict(event); unsigned.pop('event_sha256', None)
            event['event_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            previous = event['event_sha256']
        unsigned_cache = dict(cache); unsigned_cache.pop('receipt_sha256', None)
        cache['receipt_sha256'] = sha256(json.dumps(
            unsigned_cache, sort_keys=True, separators=(',', ':'), allow_nan=False,
        ).encode()).hexdigest()
        self.assertFalse(_verify_cache_receipt(
            cache, row['status'], row['task_id'], row['process_status'],
            self.authority,
        ))

    def test_cycle247_deleted_topology_pairs_and_forged_authority_reject(self):
        from src.council.workbench import _verify_cache_receipt
        row = self._run_real_topology_race('cache-auth-growth')
        self.assertEqual(row['status'], 'succeeded')

        def rehash(cache):
            previous = '0' * 64
            for sequence, event in enumerate(cache['descriptor_events']):
                event['sequence'] = sequence
                event['previous_sha256'] = previous
                unsigned = dict(event); unsigned.pop('event_sha256', None)
                event['event_sha256'] = sha256(json.dumps(
                    unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
                ).encode()).hexdigest()
                previous = event['event_sha256']
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()

        topology_indexes = [
            index for index, event in enumerate(row['python_cache']['descriptor_events'])
            if event['action'] == 'topology_observation'
        ]
        self.assertGreaterEqual(len(topology_indexes), 2)
        for remove_all in (False, True):
            cache = json.loads(json.dumps(row['python_cache']))
            selected = set(topology_indexes if remove_all else topology_indexes[:2])
            cache['descriptor_events'] = [
                event for index, event in enumerate(cache['descriptor_events'])
                if index not in selected
            ]
            rehash(cache)
            with self.subTest(remove_all=remove_all):
                self.assertFalse(_verify_cache_receipt(
                    cache, row['status'], row['task_id'], row['process_status'],
                    self.authority,
                ))

        forged_binding = json.loads(json.dumps(
            row['python_cache']['repository_directory_binding']
        ))
        forged_binding['source_revision'] = 'f' * 40
        unsigned = dict(forged_binding); unsigned.pop('binding_sha256', None)
        forged_binding['binding_sha256'] = sha256(json.dumps(
            unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
        ).encode()).hexdigest()
        self.assertFalse(_verify_cache_receipt(
            row['python_cache'], row['status'], row['task_id'], row['process_status'],
            forged_binding,
        ))

    def test_cycle247_repository_valid_ancestor_relabels_reject(self):
        from src.council.workbench import _topology_sample_id, _verify_cache_receipt
        row = self._run_real_topology_race('cache-auth-growth')
        self.assertEqual(row['status'], 'succeeded')
        original = row['python_cache']
        topology = [
            event for event in original['descriptor_events']
            if event['action'] == 'topology_observation'
        ]
        self.assertGreaterEqual(len(topology), 2)
        cache_name = 'cache-' + original['cache_nonce']
        checkout = original['repository_directory_binding']['checkout_path'].lstrip('/')
        repository_prefix = cache_name + '/' + checkout
        first_checkout_component = checkout.split('/', 1)[0]
        candidate_variants = (
            (cache_name, 'repository_ancestor', '.'),
            (cache_name + '/' + first_checkout_component, 'repository_ancestor', '.'),
            (repository_prefix + '/src', 'repository_directory', 'src'),
            (repository_prefix + '/src/vishnu', 'repository_directory', 'src/vishnu'),
        )
        actual_path = topology[0]['detail']['cache_relative_path']
        variants = tuple(
            variant for variant in candidate_variants if variant[0] != actual_path
        )[:3]
        self.assertEqual(len(variants), 3)
        for forged_path, relation, repository_relative in variants:
            cache = json.loads(json.dumps(original))
            changed = [
                event for event in cache['descriptor_events']
                if event['action'] == 'topology_observation'
            ][:2]
            for event in changed:
                detail = event['detail']
                detail['cache_relative_path'] = forged_path
                detail['path_sha256'] = sha256(forged_path.encode()).hexdigest()
                detail['repository_relation'] = relation
                detail['repository_relative_path'] = repository_relative
                detail['sample_id'] = _topology_sample_id(
                    cache['task_id_sha256'], detail,
                    event['child_before'], event['child_after'],
                )
            previous = '0' * 64
            for sequence, event in enumerate(cache['descriptor_events']):
                event['sequence'] = sequence
                event['previous_sha256'] = previous
                unsigned = dict(event); unsigned.pop('event_sha256', None)
                event['event_sha256'] = sha256(json.dumps(
                    unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
                ).encode()).hexdigest()
                previous = event['event_sha256']
            unsigned = dict(cache); unsigned.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            with self.subTest(forged_path=forged_path):
                self.assertFalse(_verify_cache_receipt(
                    cache, row['status'], row['task_id'], row['process_status'],
                    self.authority,
                ))

    def test_cycle248_pair_deletion_cannot_rebind_package_transcript_anchor(self):
        from src.council.workbench import _topology_sample_id
        row = self._run_real_topology_race('cache-auth-growth')
        self.assertEqual(row['status'], 'succeeded')
        original = self.out

        def identity(path):
            data = path.read_bytes()
            return {'sha256': sha256(data).hexdigest(), 'size_bytes': len(data)}

        for remove_all in (False, True):
            trial = self.base / ('pair-delete-all' if remove_all else 'pair-delete-one')
            shutil.copytree(original, trial)
            report = json.loads((trial / 'report.json').read_text())
            task = report['tasks'][0]
            cache = task['python_cache']
            observations = [
                event for event in cache['descriptor_events']
                if event['action'] == 'topology_observation'
            ]
            self.assertGreaterEqual(len(observations), 2)
            removed = set(
                event['event_sha256'] for event in
                (observations if remove_all else observations[:2])
            )
            cache['descriptor_events'] = [
                event for event in cache['descriptor_events']
                if event['event_sha256'] not in removed
            ]
            remaining = [
                event for event in cache['descriptor_events']
                if event['action'] == 'topology_observation'
            ]
            for index, event in enumerate(remaining):
                event['detail']['observation_index'] = index
                event['detail']['pair_index'] = index // 2
                event['detail']['attempt'] = index % 2 + 1
                event['detail']['sample_id'] = _topology_sample_id(
                    cache['task_id_sha256'], event['detail'],
                    event['child_before'], event['child_after'],
                )
            previous = '0' * 64
            for sequence, event in enumerate(cache['descriptor_events']):
                event['sequence'] = sequence
                event['previous_sha256'] = previous
                unsigned = dict(event); unsigned.pop('event_sha256', None)
                event['event_sha256'] = sha256(json.dumps(
                    unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
                ).encode()).hexdigest()
                previous = event['event_sha256']
            outcomes = [
                remaining[index + 1]['detail']['outcome']
                for index in range(0, len(remaining), 2)
            ]
            topology = cache['topology_evidence']
            topology.update(
                observation_count=len(remaining), pair_count=len(remaining) // 2,
                stable_pairs=outcomes.count('stable'),
                persistent_pairs=outcomes.count('persistent'),
                budget_exhausted_pairs=outcomes.count('budget_exhausted'),
                event_count=len(cache['descriptor_events']),
            )
            unsigned_cache = dict(cache); unsigned_cache.pop('receipt_sha256', None)
            cache['receipt_sha256'] = sha256(json.dumps(
                unsigned_cache, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            receipt = trial / 'task.json'
            receipt.write_text(json.dumps(task, sort_keys=True, separators=(',', ':')))
            checkpoint_path = trial / 'checkpoint.json'
            checkpoint = json.loads(checkpoint_path.read_text())
            checkpoint['tasks'] = report['tasks']
            checkpoint_path.write_text(json.dumps(
                checkpoint, sort_keys=True, separators=(',', ':')
            ))
            report['artifact_manifest']['task.json'] = identity(receipt)
            report['artifact_manifest']['checkpoint.json'] = identity(checkpoint_path)
            unsigned_report = dict(report); unsigned_report.pop('report_sha256', None)
            report['report_sha256'] = sha256(json.dumps(
                unsigned_report, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            (trial / 'report.json').write_text(json.dumps(
                report, sort_keys=True, separators=(',', ':')
            ))
            with self.subTest(remove_all=remove_all):
                self.assertFalse(verify_batch_report(report, trial, self.authority))

    def test_cycle248_caller_minted_and_alternate_commit_authorities_reject(self):
        report = self.run_tasks()
        forged = replace(self.authority, authority_id='caller-minted-authority')
        self.assertFalse(verify_batch_report(report, self.out, forged))
        with self.assertRaises(ValueError):
            run_batch([self.task()], root=self.root,
                      output_dir=self.base / 'forged-run', authority=forged)

        subprocess.run(
            ['git', 'commit', '--allow-empty', '-qm', 'alternate same-tree commit'],
            cwd=self.root, check=True,
        )
        alternate = load_repository_authority(
            self.root, manifest_path='authority.json', revision='HEAD'
        )
        self.assertNotEqual(alternate.source_revision, self.authority.source_revision)
        self.assertEqual(
            subprocess.check_output(
                ['git', 'rev-parse', 'HEAD^{tree}'], cwd=self.root, text=True,
            ).strip(),
            subprocess.check_output(
                ['git', 'rev-parse', f'{self.authority.source_revision}^{{tree}}'],
                cwd=self.root, text=True,
            ).strip(),
        )
        self.assertFalse(verify_batch_report(report, self.out, alternate))


    def _cycle252_readiness_fixture(self):
        current = "1" * 40
        tree = "2" * 40
        records = "3" * 40
        path = f"research/operations/authority-index/{current}.json"
        readiness = {
            "schema_version": "1.0",
            "kind": "project_om_workbench_readiness",
            "candidate_revision": current,
            "candidate_tree_sha": tree,
            "records_revision": records,
            "revision_registry": {
                "path": path, "git_blob_sha": "4" * 40,
                "sha256": "5" * 64, "size_bytes": 321,
            },
        }
        identity = {
            "operations_revision": "6" * 40,
            "path": f"research/operations/readiness/by-revision/{current}.json",
            "git_blob_sha": "7" * 40, "sha256": "8" * 64, "size_bytes": 654,
        }
        return current, tree, records, readiness, identity

    def test_cycle252_readiness_binds_exact_head_tree_and_registry(self):
        from src.council.workbench import _validate_operations_readiness
        current, tree, records, readiness, identity = self._cycle252_readiness_fixture()
        self.assertEqual(
            _validate_operations_readiness(
                readiness, identity, current=current, tree=tree
            ),
            (records, readiness["revision_registry"]),
        )

    def test_cycle252_missing_or_raced_readiness_fails_closed(self):
        from src.council.workbench import _validate_operations_readiness
        current, tree, _, readiness, identity = self._cycle252_readiness_fixture()
        for missing in ("records_revision", "revision_registry"):
            trial = dict(readiness); trial.pop(missing)
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                _validate_operations_readiness(
                    trial, identity, current=current, tree=tree
                )

    def test_cycle252_caller_selected_readiness_fields_reject(self):
        from src.council.workbench import _validate_operations_readiness
        current, tree, _, readiness, identity = self._cycle252_readiness_fixture()
        trial = dict(readiness); trial["caller_selected_authority"] = "9" * 40
        with self.assertRaises(ValueError):
            _validate_operations_readiness(trial, identity, current=current, tree=tree)
        trial = dict(readiness); trial["records_revision"] = "HEAD"
        with self.assertRaises(ValueError):
            _validate_operations_readiness(trial, identity, current=current, tree=tree)

    def test_cycle252_readiness_head_path_blob_mismatches_reject(self):
        from src.council.workbench import _validate_operations_readiness
        current, tree, _, readiness, identity = self._cycle252_readiness_fixture()
        variants = []
        trial = json.loads(json.dumps(readiness)); trial["candidate_revision"] = "a" * 40; variants.append((trial, identity))
        trial = json.loads(json.dumps(readiness)); trial["candidate_tree_sha"] = "b" * 40; variants.append((trial, identity))
        wrong_identity = dict(identity); wrong_identity["path"] = "research/operations/readiness/latest.json"; variants.append((readiness, wrong_identity))
        trial = json.loads(json.dumps(readiness)); trial["revision_registry"]["git_blob_sha"] = "not-a-blob"; variants.append((trial, identity))
        trial = json.loads(json.dumps(readiness)); trial["revision_registry"]["path"] = "research/operations/authority-index/latest.json"; variants.append((trial, identity))
        for index, (record, record_identity) in enumerate(variants):
            with self.subTest(index=index), self.assertRaises(ValueError):
                _validate_operations_readiness(
                    record, record_identity, current=current, tree=tree
                )


    def test_cycle251_revision_keyed_operations_paths_reject_non_exact_revisions(self):
        from src.council.workbench import _revision_record_path
        exact = '1' * 40
        self.assertEqual(
            _revision_record_path('research/operations/authority-index', exact),
            f'research/operations/authority-index/{exact}.json',
        )
        for value in ('HEAD', '1' * 39, '1' * 41, 'g' * 40, exact + '^'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _revision_record_path('research/operations/authority-index', value)

    def test_cycle250_diagnostic_transcript_index_changes_after_full_rebinding_deletion(self):
        row = self._run_real_topology_race('cache-auth-growth')
        self.assertEqual(row['status'], 'succeeded')
        artifact = self.base / 'diagnostic-anchor-artifact'
        raw = artifact / 'diagnostic-task-cache'; raw.mkdir(parents=True)
        (artifact / 'candidate-task-cache').mkdir()
        transcript_path = self.out / row['topology_transcript_anchor']['path']
        shutil.copy2(transcript_path, raw / 'task.transcript.json')
        with mock.patch(
            'src.council.workbench._load_operations_source_authority',
            side_effect=AssertionError('diagnostic path loaded production authority'),
        ):
            approved = build_operations_diagnostic_index(artifact)
        with mock.patch(
            'src.council.workbench._load_operations_source_authority',
            return_value=(self.authority, {'candidate_tree_sha': '0' * 40}, {}),
        ):
            candidate = build_operations_evidence_candidate(artifact)
        self.assertEqual(approved['authentication_status'], 'NON_AUTHENTICATING')
        self.assertGreater(approved['total_pair_count'], 0)
        self.assertEqual(candidate['authentication_status'], 'UNVERIFIED')
        self.assertEqual(candidate['record_count'], 0)

        for remove_all in (False, True):
            trial = self.base / ('diagnostic-delete-all' if remove_all else 'diagnostic-delete-one')
            shutil.copytree(artifact, trial)
            path = trial / 'diagnostic-task-cache/task.transcript.json'
            value = json.loads(path.read_text())
            schedule = value['expected_pair_schedule']
            value['expected_pair_schedule'] = [] if remove_all else schedule[1:]
            value['pair_count'] = len(value['expected_pair_schedule'])
            value['observation_count'] = value['pair_count'] * 2
            for pair_index, pair in enumerate(value['expected_pair_schedule']):
                pair['pair_index'] = pair_index
                pair['observation_indices'] = [pair_index * 2, pair_index * 2 + 1]
            unsigned = dict(value); unsigned.pop('transcript_sha256', None)
            value['transcript_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            path.write_text(json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n')
            with mock.patch(
                'src.council.workbench._load_operations_source_authority',
                side_effect=AssertionError('diagnostic path loaded production authority'),
            ):
                rebound = build_operations_diagnostic_index(trial)
            with mock.patch(
                'src.council.workbench._load_operations_source_authority',
                return_value=(self.authority, {'candidate_tree_sha': '0' * 40}, {}),
            ):
                still_unverified = build_operations_evidence_candidate(trial)
            with self.subTest(remove_all=remove_all):
                self.assertEqual(rebound['authentication_status'], 'NON_AUTHENTICATING')
                self.assertNotEqual(rebound['index_sha256'], approved['index_sha256'])
                self.assertNotEqual(rebound, approved)
                self.assertEqual(still_unverified['authentication_status'], 'UNVERIFIED')

        with mock.patch(
            'src.council.workbench._load_operations_source_authority',
            side_effect=ValueError('operations readiness record is missing'),
        ), self.assertRaisesRegex(ValueError, 'readiness record is missing'):
            build_operations_evidence_candidate(artifact)

        def rejected_diagnostic(name, mutate):
            trial = self.base / ('cycle288-' + name)
            shutil.copytree(artifact, trial)
            path = trial / 'diagnostic-task-cache/task.transcript.json'
            value = json.loads(path.read_text())
            mutate(value)
            unsigned = dict(value); unsigned.pop('transcript_sha256', None)
            value['transcript_sha256'] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(',', ':'), allow_nan=False,
            ).encode()).hexdigest()
            path.write_text(json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n')
            with mock.patch(
                'src.council.workbench._load_operations_source_authority',
                side_effect=AssertionError('diagnostic path loaded production authority'),
            ), self.assertRaises(ValueError):
                build_operations_diagnostic_index(trial)

        rejected_diagnostic('authentication-relabel', lambda value: value.__setitem__(
            'authentication_class', 'CANDIDATE_AUTHENTICATING'
        ))
        rejected_diagnostic('caller-authenticated-flag', lambda value: value.__setitem__(
            'authenticated', True
        ))
        rejected_diagnostic('identity-omission', lambda value: value.pop('task_id_sha256'))
        rejected_diagnostic('boolean-count', lambda value: value.__setitem__(
            'descriptor_event_count', True
        ))

    def _assert_cycle264_repository_task_eligibility_separates_zero_pair_execution(self):
        from src.council.workbench import _hash, _topology_transcript_anchor

        tasks = (
            self.task('compile', 'compile-repository-package'),
            self.task('improvement-tests', 'ok', ('compile',)),
            self.task('numerical-example', 'ok', ('compile',)),
        )
        contracts = {}
        for task in tasks:
            contracts[task.task_id] = {
                'task_id': task.task_id,
                'task_id_sha256': sha256(task.task_id.encode()).hexdigest(),
                'source_path': task.source_path,
                'owner_role': task.owner_role,
                'argv_tail': list(task.argv[1:]),
                'dependencies': list(task.dependencies),
                'authentication_eligible': task.task_id == 'compile',
            }
        authority = replace(self.authority, execution_task_contracts=contracts)
        run = self.run_tasks(tasks)
        self.assertTrue(run['all_succeeded'])
        cache = self.base / 'cycle264-candidate'; cache.mkdir()
        raw = cache / 'candidate-task-cache'; raw.mkdir()
        (cache / 'diagnostic-task-cache').mkdir()
        for task, row in zip(tasks, run['tasks']):
            transcript = _topology_transcript_anchor(
                row['python_cache'], task.task_id, authority, task
            )
            prefix = transcript['task_id_sha256'] + '-' + row['python_cache']['instance_id']
            authentication_class = transcript['authentication_class']
            contract_sha = transcript['task_contract_sha256']
            (raw / (prefix + '.receipt.json')).write_text(json.dumps({
                'task_id': task.task_id, 'task_status': row['status'],
                'process_status': row['process_status'], 'python_cache': row['python_cache'],
                'authentication_class': authentication_class,
                'task_contract_sha256': contract_sha,
            }, sort_keys=True, separators=(',', ':')) + '\n')
            (raw / (prefix + '.events.json')).write_text(json.dumps({
                'task_id_sha256': transcript['task_id_sha256'],
                'instance_id': row['python_cache']['instance_id'],
                'descriptor_events': row['python_cache']['descriptor_events'],
            }, sort_keys=True, separators=(',', ':')) + '\n')
            (raw / (prefix + '.transcript.json')).write_text(json.dumps(
                transcript, sort_keys=True, separators=(',', ':')
            ) + '\n')
        tree = subprocess.check_output(
            ['git', 'rev-parse', f'{authority.source_revision}^{{tree}}'],
            cwd=self.root, text=True,
        ).strip()
        source_record = {'candidate_tree_sha': tree}
        loader = mock.patch(
            'src.council.workbench._load_operations_source_authority',
            return_value=(authority, source_record, {}),
        )
        with loader:
            index = build_operations_evidence_candidate(cache)
        self.assertEqual(index['authentication_status'], 'VERIFIED')
        self.assertEqual(index['record_count'], 1)
        self.assertEqual(index['non_authenticating_record_count'], 2)
        self.assertGreater(index['total_pair_count'], 0)
        self.assertEqual({r['authentication_class'] for r in index['records']}, {
            'CANDIDATE_AUTHENTICATING'
        })
        self.assertEqual({r['authentication_class'] for r in index['non_authenticating_records']}, {
            'EXECUTION_NON_AUTHENTICATING'
        })

        transcript_paths = sorted(raw.glob('*.transcript.json'))
        eligible_path = next(
            path for path in transcript_paths
            if json.loads(path.read_text())['authentication_class'] == 'CANDIDATE_AUTHENTICATING'
        )
        zero_path = next(
            path for path in transcript_paths
            if json.loads(path.read_text())['authentication_class'] == 'EXECUTION_NON_AUTHENTICATING'
        )

        def rejected(name, mutate_files=None, mutate_authority=None):
            trial = self.base / ('cycle264-' + name)
            shutil.copytree(cache, trial)
            if mutate_files:
                mutate_files(trial, eligible_path.name, zero_path.name)
            selected = mutate_authority(authority) if mutate_authority else authority
            with mock.patch(
                'src.council.workbench._load_operations_source_authority',
                return_value=(selected, source_record, {}),
            ), self.assertRaises((ValueError, FileNotFoundError)):
                build_operations_evidence_candidate(trial)

        rejected('omission', lambda root, eligible, zero: [
            path.unlink() for path in (root / 'candidate-task-cache').glob(
                eligible.removesuffix('.transcript.json') + '.*.json'
            )
        ])

        def relabel(root, eligible, zero):
            path = root / 'candidate-task-cache' / eligible
            path.rename(path.with_name('0' * 64 + eligible[64:]))
        rejected('relabel', relabel)

        def rewrite(root, filename, change):
            path = root / 'candidate-task-cache' / filename
            value = json.loads(path.read_text()); change(value)
            unsigned = dict(value); unsigned.pop('transcript_sha256', None)
            value['transcript_sha256'] = _hash(unsigned)
            path.write_text(json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n')

        rejected('zero-pair-promotion', lambda root, eligible, zero: rewrite(
            root, zero, lambda value: value.update({
                'authentication_class': 'CANDIDATE_AUTHENTICATING',
                'task_contract_sha256': _hash(contracts['compile']),
            })
        ))
        rejected('foreign-revision', lambda root, eligible, zero: rewrite(
            root, eligible, lambda value: value.update({'source_revision': 'f' * 40})
        ))
        rejected('task-substitution', lambda root, eligible, zero: rewrite(
            root, eligible, lambda value: value.update({
                'task_id_sha256': contracts['improvement-tests']['task_id_sha256'],
                'authentication_class': 'EXECUTION_NON_AUTHENTICATING',
                'task_contract_sha256': _hash(contracts['improvement-tests']),
            })
        ))
        rejected('manifest-rebinding', mutate_authority=lambda original: replace(
            original,
            execution_task_contracts={
                **contracts,
                'compile': {**contracts['compile'], 'argv_tail': ['forged.py']},
            },
        ))

        def duplicate(root, eligible, zero):
            directory = root / 'candidate-task-cache'
            prefix = eligible.removesuffix('.transcript.json')
            forged = prefix[:-1] + ('0' if prefix[-1] != '0' else '1')
            for suffix in ('.receipt.json', '.events.json', '.transcript.json'):
                shutil.copy2(directory / (prefix + suffix), directory / (forged + suffix))
        rejected('mixed-index', duplicate)

    def test_cache_regressions_replay_under_distinct_hash_seeds(self):
        cases = [
            f'{__name__}.WorkbenchTests.test_compileall_cache_is_external_bounded_and_checkout_stays_clean',
            f'{__name__}.WorkbenchTests.test_task_cache_is_fresh_for_prepopulated_stale_and_concurrent_tasks',
            f'{__name__}.WorkbenchTests.test_permission_mutation_fails_closed_with_bounded_receipt',
            f'{__name__}.WorkbenchTests.test_inode_replacement_does_not_leak_original',
            f'{__name__}.WorkbenchTests.test_cache_byte_and_entry_limits_fail_closed_with_observed_counts',
            f'{__name__}.WorkbenchTests.test_semantic_cache_receipt_rejects_negative_impossible_and_rehashed_claims',
        ]
        for seed in ('23', '424242'):
            with self.subTest(seed=seed):
                env = dict(os.environ)
                env['PYTHONHASHSEED'] = seed
                env['PYTHONPATH'] = str(Path(__file__).resolve().parent)
                completed = subprocess.run(
                    [sys.executable, '-m', 'unittest', *cases],
                    cwd=Path(__file__).resolve().parents[1], env=env, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
                )
                self.assertEqual(completed.returncode, 0, completed.stdout)
                self.assertIn('Ran 6 tests', completed.stdout)
                self.assertIn('OK', completed.stdout)

    @staticmethod
    def _topology_identity(ino=11, nlink=2):
        return {"dev": 1, "ino": ino, "uid": os.geteuid(), "gid": os.getegid(),
                "mode": 0o700, "nlink": nlink}

    def test_legitimate_concurrent_topology_growth_has_one_stable_retry(self):
        from src.council.workbench import _stable_directory_nlink_retry
        self.assertTrue(_stable_directory_nlink_retry(
            self._topology_identity(nlink=2), self._topology_identity(nlink=3), 0,
            self._topology_identity(nlink=3), self._topology_identity(nlink=3), 1))

    def test_unstable_then_stable_retry_requires_all_descriptor_relations(self):
        from src.council.workbench import _stable_directory_nlink_retry
        values=(self._topology_identity(nlink=2),self._topology_identity(nlink=3),
                self._topology_identity(nlink=3),self._topology_identity(nlink=3))
        self.assertTrue(_stable_directory_nlink_retry(values[0],values[1],0,values[2],values[3],1))
        changed=dict(values[3]); changed["mode"]=0o755
        self.assertFalse(_stable_directory_nlink_retry(values[0],values[1],0,values[2],changed,1))

    def test_persistent_nlink_mutation_fails_stable_retry(self):
        from src.council.workbench import _stable_directory_nlink_retry
        self.assertFalse(_stable_directory_nlink_retry(
            self._topology_identity(nlink=2),self._topology_identity(nlink=4),0,
            self._topology_identity(nlink=4),self._topology_identity(nlink=4),1))

    def test_inode_substitution_between_topology_passes_fails(self):
        from src.council.workbench import _stable_directory_nlink_retry
        self.assertFalse(_stable_directory_nlink_retry(
            self._topology_identity(11,2),self._topology_identity(11,3),0,
            self._topology_identity(12,3),self._topology_identity(12,3),1))

    def test_topology_retry_budget_exhaustion_fails_closed(self):
        from src.council.workbench import _stable_directory_nlink_retry
        self.assertFalse(_stable_directory_nlink_retry(
            self._topology_identity(nlink=2),self._topology_identity(nlink=3),0,
            self._topology_identity(nlink=3),self._topology_identity(nlink=3),1,
            budget_available=False))

    def test_cycle282_cpython_atomic_pyc_publication_matches_captured_shape(self):
        from src.council.workbench import _cpython_atomic_cache_rename

        temporary = [
            "source.cpython-312.pyc.140610978292544",
            "file", 9, 1587306, 1000, 1000, 0o600, 1, 8192,
        ]
        final = [
            "source.cpython-312.pyc",
            "file", 9, 1587306, 1000, 1000, 0o600, 1, 8192,
        ]
        self.assertEqual(
            _cpython_atomic_cache_rename(
                {temporary[0]: temporary}, {final[0]: final}
            ),
            (temporary[0], final[0]),
        )

    def test_cycle282_cpython_atomic_pyc_publication_attacks_fail_closed(self):
        from src.council.workbench import _cpython_atomic_cache_rename

        temporary = [
            "source.cpython-312.pyc.140610978292544",
            "file", 9, 1587306, 1000, 1000, 0o600, 1, 8192,
        ]
        final = [
            "source.cpython-312.pyc",
            "file", 9, 1587306, 1000, 1000, 0o600, 1, 8192,
        ]

        def row(name, *, inode=1587306, kind="file", size=8192):
            return [name, kind, 9, inode, 1000, 1000, 0o600, 1, size]

        unrelated = row("unrelated.cpython-312.pyc.7", inode=77)
        stable = row("stable.cpython-312.pyc", inode=88)
        mutated_stable = row("stable.cpython-312.pyc", inode=89)
        attacks = (
            ("different-inode-substitution",
             {temporary[0]: temporary},
             {final[0]: row(final[0], inode=1587307)}),
            ("unrelated-deletion",
             {temporary[0]: temporary, unrelated[0]: unrelated},
             {final[0]: final}),
            ("omission", {temporary[0]: temporary}, {}),
            ("arbitrary-relabel",
             {temporary[0]: temporary},
             {"other.cpython-312.pyc": row("other.cpython-312.pyc")}),
            ("wrong-basename-cache-tag",
             {"source.cpython-311.pyc.140610978292544":
                  row("source.cpython-311.pyc.140610978292544")},
             {final[0]: final}),
            ("nonnumeric-suffix",
             {"source.cpython-312.pyc.tmp":
                  row("source.cpython-312.pyc.tmp")},
             {final[0]: final}),
            ("multiple-mixed-changes",
             {temporary[0]: temporary},
             {final[0]: final,
              "extra.cpython-312.pyc": row("extra.cpython-312.pyc", inode=91)}),
            ("temp-to-temp",
             {temporary[0]: temporary},
             {"source.cpython-312.pyc.7":
                  row("source.cpython-312.pyc.7")}),
            ("canonical-to-other",
             {final[0]: final},
             {"other.cpython-312.pyc": row("other.cpython-312.pyc")}),
            ("common-row-mutation",
             {temporary[0]: temporary, stable[0]: stable},
             {final[0]: final, mutated_stable[0]: mutated_stable}),
            ("content-size-substitution",
             {temporary[0]: temporary},
             {final[0]: row(final[0], size=8193)}),
            ("wrong-kind",
             {temporary[0]: temporary},
             {final[0]: row(final[0], kind="directory")}),
        )
        for name, before, after in attacks:
            with self.subTest(name=name):
                self.assertIsNone(_cpython_atomic_cache_rename(before, after))

    def _run_real_topology_race(self, action):
        """Use a deterministic barrier while the supervised child performs a real mutation.

        The barrier controls scheduling only.  Acceptance still comes solely from
        descriptor-relative fstat/scandir observations and their hash-chained receipt;
        no caller-provided flag or fixture bytes are treated as authentication.
        """
        import time
        real_scandir = os.scandir
        control = self.base / ("barrier-" + action)
        control.mkdir()
        ready, go, done = (control / name for name in ("ready", "go", "done"))
        released = {"done": False}

        class BarrierScan:
            def __init__(self, target):
                self.target = target
                self.inner = real_scandir(target)
                self.release = False
                if not released["done"] and isinstance(target, int):
                    try:
                        name = os.readlink(f"/proc/self/fd/{target}")
                    except OSError:
                        name = ""
                    self.release = (
                        ".project-om-cachebox-" in name
                        and "/cache-" in name
                    )

            def __enter__(self):
                self.inner.__enter__()
                return self

            def __iter__(self):
                return iter(self.inner)

            def __exit__(self, *args):
                result = self.inner.__exit__(*args)
                if self.release and ready.exists() and not released["done"]:
                    released["done"] = True
                    go.write_text("go")
                    deadline = time.monotonic() + 1.0
                    while not done.exists() and time.monotonic() < deadline:
                        time.sleep(.001)
                    if not done.exists():
                        raise RuntimeError("deterministic topology barrier timed out")
                return result

        self.out = self.base / ("race-" + action)
        with mock.patch("src.council.workbench.os.scandir", BarrierScan):
            row = self.run_tasks([
                self.task("task", action, (), str(ready), str(go), str(done))
            ])["tasks"][0]
        self.assertTrue(released["done"], "controlled topology event was not released")
        self.assertTrue(done.exists(), "supervised topology mutation did not complete")
        return row

    def test_cycle263_prewalk_nlink_growth_requires_repository_topology_closure(self):
        import time
        from src.council.workbench import (
            _close_python_cache, _empty_python_cache_receipt,
            _new_python_cache, _repository_directory_binding,
            _same_immutable_directory_identity, _sample_python_cache,
        )

        limits = WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5)

        def opened_cache(label):
            receipt = _empty_python_cache_receipt(limits, label)
            binding = _repository_directory_binding(self.authority)
            receipt["repository_directory_binding"] = json.loads(json.dumps(binding))
            receipt["_repository_cache_root_prefix"] = (
                receipt["_cache_name"] + "/" + binding["checkout_path"].lstrip("/")
            )
            handle = _new_python_cache(self.root, receipt)
            self.addCleanup(_close_python_cache, handle, receipt, limits)
            return handle, receipt

        # Deterministically create a legitimate top-level directory after the
        # descriptor baseline exists but before the first pre-walk named gate.
        handle, authentic = opened_cache("cycle263-authentic")
        legitimate = handle.path / self.root.as_posix().lstrip("/") / "src/vishnu"
        legitimate.mkdir(parents=True)
        self.assertIsNone(_sample_python_cache(
            handle, authentic, limits, time.monotonic()
        ))
        self.assertGreater(authentic["topology_evidence"]["pair_count"], 0)

        # The same nlink growth cannot admit an external name.
        external_handle, external = opened_cache("cycle263-external")
        (external_handle.path / "external").mkdir()
        self.assertEqual(_sample_python_cache(
            external_handle, external, limits, time.monotonic()
        ), "identity_changed")

        # Rebinding the canonical child name to another inode remains rejected.
        replaced_handle, replaced = opened_cache("cycle263-substitution")
        moved = replaced_handle.path.with_name(replaced_handle.path.name + ".moved")
        replaced_handle.path.rename(moved)
        replaced_handle.path.mkdir()
        self.assertEqual(_sample_python_cache(
            replaced_handle, replaced, limits, time.monotonic()
        ), "identity_changed")

        # nlink is topology state, not immutable identity; every actual identity
        # and path-binding field remains closed at the named-descriptor gate.
        with tempfile.TemporaryDirectory() as directory:
            before = os.stat(directory)
            identity = {
                "dev": before.st_dev, "ino": before.st_ino,
                "uid": before.st_uid, "gid": before.st_gid,
                "mode": stat.S_IMODE(before.st_mode), "nlink": before.st_nlink + 1,
            }
            self.assertTrue(_same_immutable_directory_identity(before, identity))
            forged = dict(identity); forged["ino"] += 1
            self.assertFalse(_same_immutable_directory_identity(before, forged))

    def test_cycle241_external_growth_and_child_substitution_reject(self):
        external = self._run_real_topology_race("cache-external-add")
        substitute = self._run_real_topology_race("cache-substitute")
        self.assertEqual(external["status"], "cleanup_failed")
        self.assertEqual(substitute["status"], "cleanup_failed")
        for row in (external, substitute):
            events = [
                event for event in row["python_cache"]["descriptor_events"]
                if event["action"] == "topology_observation"
            ]
            self.assertEqual(len(events) % 2, 0)
        external_events = [
            event for event in external["python_cache"]["descriptor_events"]
            if event["action"] == "topology_observation"
        ]
        self.assertGreaterEqual(len(external_events), 2)
        self.assertFalse(external_events[-1]["detail"]["consistent"])

    def test_authentic_topology_pair_is_raw_and_semantically_bound(self):
        from src.council.workbench import _verify_cache_receipt
        row = self._run_real_topology_race("cache-auth-growth")
        self.assertEqual(row["status"], "succeeded")
        cache = row["python_cache"]
        events = [
            event for event in cache["descriptor_events"]
            if event["action"] == "topology_observation"
        ]
        self.assertGreaterEqual(len(events), 2)
        self.assertEqual(len(events) % 2, 0)
        self.assertEqual(
            [event["detail"]["attempt"] for event in events],
            [1, 2] * (len(events) // 2),
        )
        self.assertEqual(events[1]["detail"]["outcome"], "stable")
        self.assertEqual(
            events[0]["detail"]["children_after"],
            events[1]["detail"]["children_before"],
        )
        self.assertTrue(_verify_cache_receipt(
            cache, row["status"], row["task_id"], row["process_status"],
            self.authority))

    def test_cycle241_rehashed_impossible_topology_ledgers_reject(self):
        from src.council.workbench import _topology_sample_id, _verify_cache_receipt
        row = self._run_real_topology_race("cache-auth-growth")

        def forged(change):
            cache = json.loads(json.dumps(row["python_cache"]))
            topology = [
                event for event in cache["descriptor_events"]
                if event["action"] == "topology_observation"
            ]
            change(cache, topology)
            for event in topology:
                event["detail"]["sample_id"] = _topology_sample_id(
                    cache["task_id_sha256"], event["detail"],
                    event["child_before"], event["child_after"],
                )
            previous = "0" * 64
            for sequence, event in enumerate(cache["descriptor_events"]):
                event["sequence"] = sequence
                event["previous_sha256"] = previous
                unsigned = dict(event)
                unsigned.pop("event_sha256", None)
                event["event_sha256"] = sha256(json.dumps(
                    unsigned, sort_keys=True, separators=(",", ":"),
                    allow_nan=False,
                ).encode()).hexdigest()
                previous = event["event_sha256"]
            unsigned = dict(cache)
            unsigned.pop("receipt_sha256", None)
            cache["receipt_sha256"] = sha256(json.dumps(
                unsigned, sort_keys=True, separators=(",", ":"),
                allow_nan=False,
            ).encode()).hexdigest()
            return cache

        attacks = (
            lambda c, e: e[0]["detail"].__setitem__(
                "queries_after", c["observed"]["queries"] + 1
            ),
            lambda c, e: e[0]["detail"].__setitem__(
                "depth", c["limits"]["maximum_depth"] + 1
            ),
            lambda c, e: e[1]["child_before"].__setitem__(
                "nlink", e[0]["child_after"]["nlink"] + 1
            ),
            lambda c, e: e[1]["detail"]["children_before"][0].__setitem__(
                3, e[1]["detail"]["children_before"][0][3] + 1
            ),
        )
        for index, change in enumerate(attacks):
            with self.subTest(attack=index):
                self.assertFalse(_verify_cache_receipt(
                    forged(change), row["status"], row["task_id"],
                    row["process_status"], self.authority
                ))

    def test_topology_event_budget_reserves_even_semantic_cleanup_closure(self):
        row = self._run_real_topology_race("cache-auth-growth")
        events = row["python_cache"]["descriptor_events"]
        topology = [event for event in events if event["action"] == "topology_observation"]
        self.assertLessEqual(len(events), 256)
        self.assertEqual(len(topology) % 2, 0)
        self.assertEqual(events[-1]["action"], "cleanup_completed")
        self.assertTrue(row["python_cache"]["cleanup"]["attempted"])

    def test_cycle279_package_diagnostic_codes_cover_integrity_boundaries(self):
        from src.council.workbench import (
            _PACKAGE_MISMATCH_CODES, _package_mismatch_code,
        )

        original = self.run_tasks()

        def canonical(value):
            return json.dumps(
                value, sort_keys=True, separators=(",", ":"), allow_nan=False
            ).encode()

        def trial(name, mutate_report=None, mutate_files=None, *, sync=True):
            directory = self.base / f"diagnostic-{name}"
            shutil.copytree(self.out, directory)
            report = json.loads(json.dumps(original))
            if mutate_files is not None:
                mutate_files(directory, report)
            if mutate_report is not None:
                mutate_report(report)
            if sync:
                unsigned = dict(report)
                unsigned.pop("report_sha256", None)
                report["report_sha256"] = sha256(canonical(unsigned)).hexdigest()
                (directory / "report.json").write_bytes(canonical(report))
            return _package_mismatch_code(report, directory, self.authority)

        cases = {
            "header": trial(
                "header", lambda report: report.__setitem__("schema_version", "forged")
            ),
            "report_hash": trial(
                "report-hash", lambda report: report.__setitem__("all_succeeded", False),
                sync=False,
            ),
            "checkpoint_tasks": trial(
                "checkpoint",
                mutate_files=lambda directory, report: self._edit_json(
                    directory / "checkpoint.json",
                    lambda checkpoint: checkpoint.__setitem__("tasks", []),
                ),
            ),
            "artifact_manifest": trial(
                "manifest", lambda report: report.__setitem__("artifact_manifest", None)
            ),
            "artifact_closure": trial(
                "closure",
                lambda report: report["artifact_manifest"].pop("checkpoint.json"),
            ),
            "artifact_identity": trial(
                "identity",
                lambda report: report["artifact_manifest"].__setitem__(
                    "checkpoint.json", {"sha256": "0" * 64}
                ),
            ),
            "artifact_hash": trial(
                "hash",
                lambda report: report["artifact_manifest"]["checkpoint.json"].__setitem__(
                    "sha256", "0" * 64
                ),
            ),
            "malformed": trial(
                "malformed", lambda report: report.__setitem__("task_plan", None)
            ),
        }
        self.assertEqual(cases, {name: name for name in cases})
        self.assertTrue(set(cases) <= _PACKAGE_MISMATCH_CODES)

        report_bytes_dir = self.base / "diagnostic-report-bytes"
        shutil.copytree(self.out, report_bytes_dir)
        report = json.loads(json.dumps(original))
        report["all_succeeded"] = False
        unsigned = dict(report); unsigned.pop("report_sha256", None)
        report["report_sha256"] = sha256(canonical(unsigned)).hexdigest()
        self.assertEqual(
            _package_mismatch_code(report, report_bytes_dir, self.authority),
            "report_bytes",
        )

        with mock.patch(
            "src.council.workbench._verify_topology_transcript_anchor",
            return_value=False,
        ):
            self.assertEqual(
                _package_mismatch_code(original, self.out, self.authority),
                "transcript_semantics",
            )
        with mock.patch("src.council.workbench._verify_cache_receipt", return_value=False):
            self.assertEqual(
                _package_mismatch_code(original, self.out, self.authority),
                "cache_receipt",
            )

        receipt_dir = self.base / "diagnostic-receipt"
        shutil.copytree(self.out, receipt_dir)
        receipt = receipt_dir / "task.json"
        receipt.write_text("{}\n")
        report = json.loads(json.dumps(original))
        report["artifact_manifest"]["task.json"] = {
            "sha256": sha256(receipt.read_bytes()).hexdigest(),
            "size_bytes": len(receipt.read_bytes()),
        }
        unsigned = dict(report); unsigned.pop("report_sha256", None)
        report["report_sha256"] = sha256(canonical(unsigned)).hexdigest()
        (receipt_dir / "report.json").write_bytes(canonical(report))
        self.assertEqual(
            _package_mismatch_code(report, receipt_dir, self.authority),
            "task_receipt",
        )

        output_dir = self.base / "diagnostic-output"
        shutil.copytree(self.out, output_dir)
        log_path = output_dir / "task.log"
        log_path.write_bytes(b"changed\n")
        report = json.loads(json.dumps(original))
        report["artifact_manifest"]["task.log"] = {
            "sha256": sha256(log_path.read_bytes()).hexdigest(),
            "size_bytes": len(log_path.read_bytes()),
        }
        unsigned = dict(report); unsigned.pop("report_sha256", None)
        report["report_sha256"] = sha256(canonical(unsigned)).hexdigest()
        (output_dir / "report.json").write_bytes(canonical(report))
        self.assertEqual(
            _package_mismatch_code(report, output_dir, self.authority),
            "task_output",
        )

        path_dir = self.base / "diagnostic-path"
        shutil.copytree(self.out, path_dir)
        external_log = self.base / "external-task.log"
        shutil.copy2(path_dir / "task.log", external_log)
        (path_dir / "task.log").unlink()
        (path_dir / "task.log").symlink_to(external_log)
        self.assertEqual(
            _package_mismatch_code(original, path_dir, self.authority),
            "artifact_path",
        )

    @staticmethod
    def _edit_json(path, change):
        value = json.loads(path.read_text())
        change(value)
        path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")))

    def test_cycle279_test_only_capture_retains_failed_staging_and_clause(self):
        import inspect
        from src.council.workbench import (
            _run_batch_for_test_diagnostic, run_batch as public_run_batch,
        )

        self.assertNotIn("failed_staging", inspect.signature(public_run_batch).parameters)
        capture = self.base / "failed-staging"
        with mock.patch(
            "src.council.workbench._verify_cache_receipt",
            side_effect=[True, False],
        ):
            with self.assertRaisesRegex(RuntimeError, r"\[cache_receipt\]"):
                _run_batch_for_test_diagnostic(
                    [self.task()], root=self.root,
                    output_dir=self.base / "never-published",
                    failed_staging_dir=capture, authority=self.authority,
                    limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5),
                    run_id="cycle279-controlled-fault",
                )
        self.assertFalse((self.base / "never-published").exists())
        self.assertEqual(
            (capture / "package-mismatch-code.txt").read_text(),
            "cache_receipt\n",
        )
        self.assertTrue((capture / "report.json").is_file())
        self.assertTrue((capture / "checkpoint.json").is_file())

        public_output = self.base / "public-failure"
        with mock.patch("src.council.workbench._verify_package_bytes", return_value=False):
            with self.assertRaisesRegex(
                RuntimeError, r"^workbench package failed internal verification$"
            ):
                run_batch(
                    [self.task()], root=self.root, output_dir=public_output,
                    authority=self.authority,
                    limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5),
                    run_id="cycle279-production-generic-failure",
                )
        self.assertFalse(public_output.exists())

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
        ledger_rel = 'research/operations/workbench/ledgers/cycle273-current.jsonl'
        pointer_rel = 'research/operations/workbench/current-ledger.json'
        readiness_rel = 'research/operations/workbench/readiness/cycle273.json'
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
        operations_authority_rel = 'research/operations/workbench/authorities/cycle273.json'
        operations_authority = {
            'schema_version': '1.0', 'state': 'reserved', 'task_id': 'P1-W01-recovery-6',
            'reservation_id': 'cycle273-p1-w01-recovery-6', 'source_revision': revision,
            'source_tree': source_tree,
            'repository_authority': {
                'path': authority.manifest_path,
                'git_blob_sha': authority.manifest_git_blob_sha,
                'sha256': authority.manifest_sha256,
                'size_bytes': len((root / authority.manifest_path).read_bytes()),
            },
            'authorized_execution': 'cycle273-exact-head-workbench-evidence',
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
            'reservation_id': 'cycle273-p1-w01-recovery-6', 'source_revision': revision,
            'ledger': {'path': ledger_rel, 'git_blob_sha': ledger_blob,
                       'sha256': sha256(ledger.read_bytes()).hexdigest(),
                       'size_bytes': len(ledger.read_bytes()), 'head': head_row['entry_sha256'],
                       'sequence': head_row['sequence']},
            'authority_sha256': operations_authority_identity['sha256'],
            'allocation_sha256': allocation.sha256,
            'workflow_sha256': authority.files['.github/workflows/cycle273-workbench-evidence.yml'].sha256,
            'history_digest': digest(history),
            'authorized_execution': 'cycle273-exact-head-workbench-evidence',
        }
        pointer_path = operations / pointer_rel; pointer_path.parent.mkdir(parents=True, exist_ok=True)
        pointer_path.write_text(canonical(pointer) + '\n')
        subprocess.run(['git', 'add', '.'], cwd=operations, check=True)
        subprocess.run(['git', 'commit', '-qm', 'pointer'], cwd=operations, check=True)
        pointer_blob = subprocess.check_output(['git', 'rev-parse', f'HEAD:{pointer_rel}'], cwd=operations, text=True).strip()
        readiness = {
            'schema_version': '1.0', 'state': 'reserved', 'task_id': 'P1-W01-recovery-6',
            'reservation_id': 'cycle273-p1-w01-recovery-6', 'source_revision': revision,
            'source_tree': source_tree,
            'authority': operations_authority_identity,
            'allocation': {'path': authority.case_allocation_path,
                           'git_blob_sha': allocation.git_blob_sha, 'sha256': allocation.sha256,
                           'size_bytes': allocation.size_bytes},
            'workflow': {'path': '.github/workflows/cycle273-workbench-evidence.yml',
                         'git_blob_sha': authority.files['.github/workflows/cycle273-workbench-evidence.yml'].git_blob_sha,
                         'sha256': authority.files['.github/workflows/cycle273-workbench-evidence.yml'].sha256,
                         'size_bytes': authority.files['.github/workflows/cycle273-workbench-evidence.yml'].size_bytes},
            'pointer': {'path': pointer_rel, 'git_blob_sha': pointer_blob,
                        'sha256': sha256(pointer_path.read_bytes()).hexdigest(),
                        'size_bytes': len(pointer_path.read_bytes())},
            'authorized_execution': 'cycle273-exact-head-workbench-evidence',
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
            isolated_env = dict(os.environ)
            standalone_task_cache = Path(temporary) / 'standalone-task-cache'
            standalone_task_cache.mkdir(mode=0o700)
            isolated_env['PROJECT_OM_RAW_TASK_CACHE_EVIDENCE'] = str(
                standalone_task_cache
            )
            completed = subprocess.run(
                command, cwd=root, text=True, env=isolated_env,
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
                '--operations-root', str(operations), '--run-id', 'cycle273-first',
            ], cwd=root, env=fixture_env, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(0, first.returncode, first.stdout)
            second = subprocess.run([
                sys.executable, '-m', 'examples.run_protected_evaluation',
                '--output', str(Path(temporary) / 'second'), '--source-revision', revision,
                '--operations-root', str(operations), '--run-id', 'cycle273-second',
            ], cwd=root, env=fixture_env, text=True,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertNotEqual(0, second.returncode)
            self.assertIn('operations repository must be clean', second.stdout)


if __name__=='__main__': unittest.main()
