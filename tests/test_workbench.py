import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from src.council.workbench import WorkLimits, WorkTask, run_batch, snapshot, verify_batch_report


@unittest.skipUnless(os.name == 'posix', 'POSIX process-group supervisor')
class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'repo'; self.root.mkdir()
        (self.root / 'source.py').write_text('# test fixture\n')
        self.out = self.base / 'evidence'

    def task(self, name='task', code='print("ok")', deps=()):
        return WorkTask(name, (sys.executable, '-c', code), deps)

    def run_tasks(self, tasks=None, **kwargs):
        args = dict(root=self.root, output_dir=self.out, source_revision='a'*40,
                    source_paths=['source.py'], limits=WorkLimits(task_timeout_seconds=2, batch_timeout_seconds=5))
        args.update(kwargs)
        return run_batch(tasks if tasks is not None else [self.task()], **args)

    def test_executes_real_command_and_preserves_log(self):
        r = self.run_tasks()
        self.assertTrue(r['all_succeeded'])
        self.assertEqual(r['tasks'][0]['returncode'], 0)
        self.assertIsInstance(r['tasks'][0]['pid'], int)
        self.assertEqual((self.out / 'task.log').read_text(), 'ok\n')
        self.assertTrue(verify_batch_report(r, self.out))
        self.assertEqual(r['independent_model_agents_started'], 0)
        self.assertFalse(r['native_chatgpt_settings_changed'])
        self.assertFalse(r['research_quality_certified'])

    def test_dependency_only_runs_after_success(self):
        r = self.run_tasks([self.task('b', 'print("b")', ('a',)), self.task('a')])
        rows = {x['task_id']: x for x in r['tasks']}
        self.assertGreaterEqual(rows['b']['started_at'], rows['a']['finished_at'])
        self.assertTrue(r['all_succeeded'])

    def test_failure_blocks_dependents_but_not_independent_task(self):
        r = self.run_tasks([self.task('bad','raise RuntimeError("test")'),
                            self.task('blocked', deps=('bad',)), self.task('other')])
        rows = {x['task_id']: x for x in r['tasks']}
        self.assertEqual(rows['bad']['status'], 'failed')
        self.assertEqual(rows['blocked']['status'], 'blocked_dependency')
        self.assertIsNone(rows['blocked']['pid'])
        self.assertEqual(rows['other']['status'], 'succeeded')
        self.assertFalse((self.out / 'blocked.log').exists())
        self.assertFalse(r['all_succeeded'])

    def test_timeout_terminates_hanging_command(self):
        r = self.run_tasks([self.task(code='import time; time.sleep(10)')],
                           limits=WorkLimits(task_timeout_seconds=.15, batch_timeout_seconds=2))
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'timed_out')
        self.assertLess(row['duration_seconds'], 2)
        self.assertIsNotNone(row['returncode'])

    def test_batch_budget_leaves_other_jobs_unexecuted(self):
        r = self.run_tasks([self.task('a','import time; time.sleep(10)'),self.task('b')],
                           limits=WorkLimits(parallel_commands=1,task_timeout_seconds=5,batch_timeout_seconds=.15))
        self.assertEqual([t['status'] for t in r['tasks']], ['batch_timeout','blocked_budget'])

    def test_output_limit_retains_bounded_bytes(self):
        r = self.run_tasks([self.task(code='print("x" * 10000)')],
                           limits=WorkLimits(output_limit_bytes=128))
        row = r['tasks'][0]
        self.assertEqual(row['status'], 'output_limit')
        self.assertEqual(row['output_bytes'], 128)
        self.assertEqual((self.out / 'task.log').stat().st_size, 128)

    def test_two_real_processes_can_overlap(self):
        r = self.run_tasks([self.task('a','import time; time.sleep(.2)'),
                            self.task('b','import time; time.sleep(.2)')])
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

    def test_unsafe_task_names_rejected(self):
        for name in ['../outside','', 'a/b','a\\b']:
            with self.subTest(name=name), self.assertRaises(ValueError): self.task(name)

    def test_duplicate_dependencies_and_mutable_argv_rejected(self):
        with self.assertRaises(ValueError): self.task(deps=('a','a'))
        with self.assertRaises(ValueError): WorkTask('a', [sys.executable,'-c','print(1)'])

    def test_no_overwrite_of_old_evidence(self):
        self.out.mkdir(); (self.out / 'keep').write_text('keep')
        with self.assertRaises(FileExistsError): self.run_tasks()
        self.assertEqual((self.out / 'keep').read_text(), 'keep')

    def test_declared_source_mutation_is_detected(self):
        r = self.run_tasks([self.task(code='from pathlib import Path; Path("source.py").write_text("changed")')])
        self.assertEqual(r['tasks'][0]['status'], 'succeeded')
        self.assertFalse(r['source_snapshot_unchanged'])
        self.assertFalse(r['all_succeeded'])

    def test_source_deletion_is_detected(self):
        r = self.run_tasks([self.task(code='from pathlib import Path; Path("source.py").unlink()')])
        self.assertFalse(r['source_snapshot_unchanged'])

    def test_source_path_escape_rejected(self):
        for sources in [['../outside'],['/etc/passwd'],['source.py','source.py'],[]]:
            with self.subTest(sources=sources),self.assertRaises(ValueError): self.run_tasks(source_paths=sources)

    def test_symlink_escape_rejected(self):
        other=self.base/'outside';other.write_text('outside')
        (self.root / 'link').symlink_to(other)
        with self.assertRaises(ValueError): self.run_tasks(source_paths=['link'])

    def test_missing_source_fails_before_output_creation(self):
        with self.assertRaises(FileNotFoundError): self.run_tasks(source_paths=['absent'])
        self.assertFalse(self.out.exists())

    def test_bad_source_revision_rejected(self):
        with self.assertRaises(ValueError): self.run_tasks(source_revision='unknown')

    def test_private_env_var_not_inherited(self):
        os.environ['OM_TEST_SECRET']='do-not-pass'
        self.addCleanup(os.environ.pop,'OM_TEST_SECRET',None)
        r=self.run_tasks([self.task(code='import os; print(os.getenv("OM_TEST_SECRET","ABSENT"))')])
        self.assertEqual((self.out / 'task.log').read_text(),'ABSENT\n')
        self.assertTrue(r['all_succeeded'])

    def test_metadata_and_log_tampering_detected(self):
        r=self.run_tasks()
        altered=json.loads(json.dumps(r));altered['all_succeeded']=False
        self.assertFalse(verify_batch_report(altered,self.out))
        (self.out/'task.log').write_text('edited')
        self.assertFalse(verify_batch_report(r,self.out))

    def test_missing_log_detected(self):
        r=self.run_tasks();(self.out/'task.log').unlink()
        self.assertFalse(verify_batch_report(r,self.out))

    def test_checkpoint_and_receipts_persisted(self):
        r=self.run_tasks()
        self.assertEqual(json.loads((self.out/'checkpoint.json').read_text())['tasks'],r['tasks'])
        self.assertEqual(json.loads((self.out/'task.json').read_text()),r['tasks'][0])
        self.assertEqual(json.loads((self.out/'report.json').read_text()),r)

    def test_child_inherited_pipe_cannot_hang_forever(self):
        code='import subprocess,sys; subprocess.Popen([sys.executable,"-c","import time;time.sleep(10)"]);print("parent exit")'
        r=self.run_tasks([self.task(code=code)],limits=WorkLimits(task_timeout_seconds=.2,batch_timeout_seconds=2))
        self.assertEqual(r['tasks'][0]['status'],'timed_out')
        self.assertLess(r['tasks'][0]['duration_seconds'],2)


if __name__=='__main__': unittest.main()
