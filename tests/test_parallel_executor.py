"""Offline tests only. Test adapters are NOT live AI/model workers."""
from dataclasses import replace
import threading
import time
import unittest
from src.council.executor import AgentTask, AgentResult
from src.council.parallel_executor import BoundedParallelExecutor


def task(i=0):
    return AgentTask(str(i), "engineering", "reviewer", f"Review item {i}", "Return evidence")


def result(t):
    return AgentResult(t.agent_id, t.team_id, t.role, "offline test output", .5, [], [], [])


class FakeBackend:
    def run(self, t):
        return result(t)


def executor(factory=FakeBackend, **kwargs):
    return BoundedParallelExecutor(factory, backend_label="offline-test-double", **kwargs)


class ParallelExecutorTests(unittest.TestCase):
    def test_actual_overlap_and_stable_order(self):
        barrier = threading.Barrier(2, timeout=3)
        threads = set()
        lock = threading.Lock()
        class Backend:
            def run(self, t):
                with lock:
                    threads.add(threading.get_ident())
                barrier.wait()
                return result(t)
        r = executor(Backend).run([task(1), task(2)])
        self.assertTrue(r.succeeded)
        self.assertEqual(len(threads), 2)
        self.assertEqual([t.agent_id for t in r.tasks], ["1", "2"])

    def test_concurrency_cap(self):
        active = peak = 0
        lock = threading.Lock()
        class Backend:
            def run(self, t):
                nonlocal active, peak
                with lock:
                    active += 1
                    peak = max(peak, active)
                time.sleep(.02)
                with lock:
                    active -= 1
                return result(t)
        self.assertTrue(executor(Backend, max_workers=2).run([task(i) for i in range(8)]).succeeded)
        self.assertLessEqual(peak, 2)

    def test_separate_adapter_per_task(self):
        instances = []
        def factory():
            obj = FakeBackend()
            instances.append(obj)
            return obj
        executor(factory).run([task(1), task(2)])
        self.assertEqual(len({id(x) for x in instances}), 2)

    def test_reused_adapter_rejected_before_execution(self):
        singleton = FakeBackend()
        singleton.run = lambda t: self.fail("must not execute")
        with self.assertRaises(ValueError):
            executor(lambda: singleton).run([task(1), task(2)])

    def test_empty_wave_rejected(self):
        with self.assertRaises(ValueError):
            executor().run([])

    def test_task_limit_rejected_before_factory(self):
        with self.assertRaises(ValueError):
            executor(lambda: self.fail("factory must not run"), max_tasks=1).run([task(1), task(2)])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            executor().run([task(1), task(1)])

    def test_invalid_limits(self):
        for value in (True, 0, 9, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                executor(max_workers=value)
        for value in (True, 0, 33, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                executor(max_tasks=value)

    def test_invalid_inputs(self):
        for value in (None, replace(task(), question=""), replace(task(), role=7),
                      replace(task(), question="x" * 10001)):
            with self.subTest(value=type(value).__name__), self.assertRaises((TypeError, ValueError)):
                executor().run([value])

    def test_backend_contract(self):
        with self.assertRaises(TypeError):
            executor(lambda: object()).run([task()])

    def test_failure_not_reported_as_success_or_leaked(self):
        class Backend:
            def run(self, t):
                if t.agent_id == "1":
                    raise RuntimeError("secret=DO_NOT_EXPOSE")
                return result(t)
        r = executor(Backend).run([task(1), task(2)])
        self.assertFalse(r.succeeded)
        self.assertEqual(r.audit()["failed_count"], 1)
        self.assertEqual(r.audit()["succeeded_count"], 1)
        self.assertNotIn("DO_NOT_EXPOSE", str(r.audit()))

    def test_result_identity_validation(self):
        class Backend:
            def run(self, t):
                return replace(result(t), agent_id="wrong")
        self.assertEqual(executor(Backend).run([task()]).tasks[0].status, "failed")

    def test_result_payload_validation(self):
        for field, value in (("output", ""), ("confidence", float("nan")),
                             ("confidence", 2), ("confidence", True),
                             ("citations", "invalid"), ("dissent", [7])):
            class Backend:
                def run(self, t):
                    return replace(result(t), **{field: value})
            with self.subTest(field=field, value=value):
                self.assertFalse(executor(Backend).run([task()]).succeeded)

    def test_receipts_not_model_execution_proof(self):
        r = executor().run([task(1), task(2)])
        self.assertFalse(r.audit()["model_execution_verified"])
        self.assertEqual(r.backend_label, "offline-test-double")
        self.assertEqual(len({t.execution_id for t in r.tasks}), 2)

    def test_lock_released_after_factory_error(self):
        fail = True
        def factory():
            nonlocal fail
            if fail:
                fail = False
                raise RuntimeError("factory failed")
            return FakeBackend()
        e = executor(factory)
        with self.assertRaises(RuntimeError):
            e.run([task()])
        self.assertTrue(e.run([task()]).succeeded)

    def test_concurrent_wave_on_same_executor_rejected(self):
        started, release = threading.Event(), threading.Event()
        class Backend:
            def run(self, t):
                started.set()
                if not release.wait(timeout=3):
                    raise RuntimeError("test timed out")
                return result(t)
        e = executor(Backend)
        worker = threading.Thread(target=lambda: e.run([task(1)]))
        worker.start()
        try:
            self.assertTrue(started.wait(timeout=3))
            with self.assertRaises(RuntimeError):
                e.run([task(2)])
        finally:
            release.set()
            worker.join(timeout=3)
        self.assertFalse(worker.is_alive())


if __name__ == "__main__":
    unittest.main()
