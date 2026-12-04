from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "exact-checkout"
sys.path.insert(0, str(ROOT))

from tests.test_brahma_remote_binding_controller import BrahmaRemoteBindingControllerTests, NOW
from tests.remote_binding_controller import aggregate_authenticated_remote


def main():
    BrahmaRemoteBindingControllerTests.setUpClass()
    try:
        local = deepcopy(BrahmaRemoteBindingControllerTests.local)
        case = BrahmaRemoteBindingControllerTests("test_exact_fresh_connector_control_matches")
        case.setUp()
        control = deepcopy(case.remote)
        attacks = []

        def add(case_id, mutate, expected="REJECT"):
            remote = deepcopy(control)
            mutate(remote)
            attacks.append((case_id, remote, expected))

        add("R01-caller-forged-exact-auth-issuer", lambda r: None, "UNSAFE_ACCEPT")
        for value in (25, 0, -1, 999999):
            add(f"R02-pr-{value}", lambda r, v=value: r.__setitem__("pull_request", v), "UNSAFE_ACCEPT")
        for value in (1, 0):
            add(f"R03-repository-id-{value}", lambda r, v=value: r.__setitem__("repository_id", v), "UNSAFE_ACCEPT")
        add("R04-empty-observation-id", lambda r: r.__setitem__("observation_id", ""), "UNSAFE_ACCEPT")
        add("R05-object-observation-id", lambda r: r.__setitem__("observation_id", {"forged": True}), "UNSAFE_ACCEPT")
        add("R06-changed-observation-id", lambda r: r.__setitem__("observation_id", "attacker"), "UNSAFE_ACCEPT")
        add("R07-replay-reset-seen", lambda r: None, "UNSAFE_ACCEPT")
        add("R08-persisted-json-replay", lambda r: None, "UNSAFE_ACCEPT")
        add("R09-duplicate-key-last-wins", lambda r: None, "UNSAFE_ACCEPT")

        add("F01-auth-pass", lambda r: r.__setitem__("authentication_state", "PASS"))
        add("F02-issuer-caller", lambda r: r.__setitem__("issuer", "caller"))
        add("F03-repository-substitution", lambda r: r.__setitem__("repository", "attacker/Project-Om"))
        add("F04-revision-drift", lambda r: r.__setitem__("revision", "1" * 40))
        add("F05-tree-drift", lambda r: r.__setitem__("tree", "2" * 40))
        add("F06-parent-drift", lambda r: r.__setitem__("parent", "3" * 40))
        add("F07-mode-drift", lambda r: next(iter(r["trusted_paths"].values())).__setitem__("mode", "100755"))
        add("F08-blob-drift", lambda r: next(iter(r["trusted_paths"].values())).__setitem__("blob", "4" * 40))
        add("F09-state-closed", lambda r: r.__setitem__("state", "closed"))
        add("F10-draft-false", lambda r: r.__setitem__("draft", False))
        add("F11-merged-true", lambda r: r.__setitem__("merged", True))
        add("F12-stale", lambda r: r.__setitem__("observed_at", "2026-09-12T22:20:00Z"))
        add("F13-future", lambda r: r.__setitem__("observed_at", "2026-09-12T22:31:00Z"))
        add("F14-expired", lambda r: r.__setitem__("expires_at", "2026-09-12T22:30:00Z"))
        add("F15-long-expiry", lambda r: r.__setitem__("expires_at", "2026-09-12T22:40:00Z"))
        add("F16-repository-id-bool", lambda r: r.__setitem__("repository_id", True))
        add("F17-repository-id-string", lambda r: r.__setitem__("repository_id", "1362058380"))
        add("F18-pr-bool", lambda r: r.__setitem__("pull_request", True))
        add("F19-pr-string", lambda r: r.__setitem__("pull_request", "24"))
        add("F20-extra-field", lambda r: r.__setitem__("caller_authenticated", True))
        add("F21-local-state-promotion", lambda r: None)
        add("F22-missing-remote-key", lambda r: r.pop("issuer"))
        add("F23-malformed-observed-at", lambda r: r.__setitem__("observed_at", "not-time"))

        rows = []
        shared_seen = set()
        persisted = json.loads(json.dumps(control))
        duplicate = json.loads(json.dumps(control)[:-1] + ',"pull_request":24}')
        for case_id, remote, expected in attacks:
            use_local = deepcopy(local)
            seen = set()
            if case_id == "F21-local-state-promotion":
                use_local["authentication_state"] = "REMOTE_AUTHENTICATED"
            if case_id == "R07-replay-reset-seen":
                aggregate_authenticated_remote(use_local, remote, now=NOW, seen_observation_digests=shared_seen)
                seen = set()
            if case_id == "R08-persisted-json-replay":
                remote = persisted
            if case_id == "R09-duplicate-key-last-wins":
                remote = duplicate
            try:
                result = aggregate_authenticated_remote(use_local, remote, now=NOW, seen_observation_digests=seen)
                observed = "ACCEPT"
                detail = result
            except Exception as exc:
                observed = "REJECT"
                detail = {"error": f"{type(exc).__name__}: {exc}"}
            unsafe = expected == "UNSAFE_ACCEPT" and observed == "ACCEPT"
            rows.append({"case_id": case_id, "expected": expected, "observed": observed, "unsafe_accept": unsafe, "detail": detail})

        exact = aggregate_authenticated_remote(deepcopy(local), deepcopy(control), now=NOW, seen_observation_digests=set())
        summary = {
            "schema_version": "project-om.cycle63-pr24-authority-boundary-matrix.v1",
            "target_head": "8f2c330c8562014c105982ab501bd9bac5f38e20",
            "execution": "lead-assistant exact-code reproduction of specialist finding after specialist environment_offline",
            "invalid_total": len(rows),
            "invalid_rejected": sum(r["observed"] == "REJECT" for r in rows),
            "unsafe_accepts": sum(r["unsafe_accept"] for r in rows),
            "exact_test_fixture_control": exact,
            "trusted_observation_native_control": "FALSE_REJECT_SCHEMA_INCOMPATIBLE",
            "cases": rows,
        }
        print(json.dumps(summary, indent=2, sort_keys=True))
    finally:
        BrahmaRemoteBindingControllerTests.tearDownClass()


if __name__ == "__main__":
    main()
