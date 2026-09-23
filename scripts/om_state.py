#!/usr/bin/env python3
"""Query the operational record without loading it into a context window.

`research/operations/state.json` is ~3.6 MB, roughly 954,000 tokens. That is
larger than any context window this repository's agents run in, so an agent
that reads it whole cannot finish the read. 56% of those bytes are the
`output` field: the full prose report of every task that ever ran.

So this reads the file on disk, in a subprocess, and prints only the rows
asked for. A targeted query is a few hundred tokens against ~954,000.

Nothing here writes. The manifest is append-only history and a query tool has
no business modifying it.

**The manifest is not on `main`.** `research/operations/state.json` and
`research/operations/MANIFEST-OF-RECORD.md` both live on the long-lived
`om-research-operations` branch; `main` carries code. That split looks
deliberate -- a 46 MB operational record does not belong in a code branch --
but nothing in the repository stated it, so this script ran from `main` and
found nothing. To query the record:

    git worktree add ../om-ops origin/om-research-operations
    cd ../om-ops && python3 path/to/om_state.py summary

    om_state.py summary
    om_state.py team safety_ethics_governance --status failed
    om_state.py task phase1-brahma-blueprint-readiness-1/systems_control...
    om_state.py output <task_id>          # the one field worth paging
    om_state.py undeclared                # teams that ran but aren't declared
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

#: The manifest of record. See research/operations/MANIFEST-OF-RECORD.md --
#: three other manifests exist on this branch and all three are stale.
STATE = Path("research/operations/state.json")
REGISTRY = Path("agents/council.yaml")

#: Fields that make a row cheap. `output`, `provenance` and
#: `acceptance_criteria` are 79% of the file between them and are fetched
#: one task at a time, never in a listing.
LEAN = ("task_id", "agent_id", "status", "finished_at", "execution_reference")


def load(path: Path | None = None) -> dict:
    # Resolved at call time, not bound at import: a default argument would
    # capture the module constant once and ignore any later reassignment,
    # which is exactly how a test that repoints STATE ends up silently
    # reading the real 3.6 MB manifest instead of its fixture.
    path = STATE if path is None else path
    if not path.exists():
        sys.exit(
            f"{path} not found.\n"
            "The operational record is not on `main` -- it lives on the "
            "`om-research-operations` branch. Run this from a checkout of "
            "that branch:\n"
            "  git worktree add ../om-ops origin/om-research-operations"
        )
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def team_of(task: dict) -> str:
    """Team half of `team::role`, or empty when the record has no agent_id."""
    agent = task.get("agent_id") or ""
    return agent.split("::")[0] if "::" in agent else ""


def lean_row(task: dict) -> dict:
    return {k: task.get(k) for k in LEAN}


def declared_teams(path: Path | None = None) -> set[str]:
    """Team ids from the registry, read without a YAML dependency.

    The registry is a flat `- id: name` list, so a dependency-free read keeps
    this script runnable in a bare interpreter. If the file ever grows nested
    ids this will under-report, which is why it only feeds the `undeclared`
    report and never a routing decision.
    """
    path = REGISTRY if path is None else path
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("- id:"):
            ids.add(stripped.split(":", 1)[1].strip())
    return ids


def cmd_summary(state: dict, _args: argparse.Namespace) -> None:
    tasks = state["tasks"]
    print(f"manifest revision {state.get('manifest_revision')}  "
          f"updated {state.get('updated_at')}  tasks {len(tasks)}")

    by_status = Counter(t.get("status") or "?" for t in tasks)
    print("\nstatus:")
    for status, n in by_status.most_common():
        print(f"  {status:14} {n:4}")

    print("\nper team (completed / failed / other):")
    teams = sorted({team_of(t) for t in tasks} - {""})
    declared = declared_teams()
    for team in teams:
        rows = [t for t in tasks if team_of(t) == team]
        counts = Counter(r.get("status") for r in rows)
        done = counts.get("completed", 0)
        failed = counts.get("failed", 0)
        other = len(rows) - done - failed
        # A team that runs while absent from the registry is the finding this
        # column exists to surface; it is not a formatting detail.
        mark = "" if team in declared else "   <- NOT DECLARED"
        print(f"  {team:32} {done:4} / {failed:4} / {other:3}{mark}")


def cmd_team(state: dict, args: argparse.Namespace) -> None:
    rows = [t for t in state["tasks"] if team_of(t) == args.team]
    if args.status:
        rows = [t for t in rows if t.get("status") == args.status]
    rows.sort(key=lambda t: t.get("finished_at") or "")
    for task in rows[: args.limit]:
        print(json.dumps(lean_row(task)))
    print(f"# {len(rows)} rows ({min(len(rows), args.limit)} shown)",
          file=sys.stderr)


def cmd_status(state: dict, args: argparse.Namespace) -> None:
    rows = [t for t in state["tasks"] if t.get("status") == args.status]
    rows.sort(key=lambda t: t.get("finished_at") or "")
    for task in rows[: args.limit]:
        print(json.dumps(lean_row(task)))
    print(f"# {len(rows)} rows ({min(len(rows), args.limit)} shown)",
          file=sys.stderr)


def find_task(state: dict, task_id: str) -> dict:
    for task in state["tasks"]:
        if task.get("task_id") == task_id:
            return task
    sys.exit(f"no task with id {task_id!r}")


def cmd_task(state: dict, args: argparse.Namespace) -> None:
    """One task without its `output`, which is fetched separately on purpose."""
    task = dict(find_task(state, args.task_id))
    dropped = task.pop("output", None)
    print(json.dumps(task, indent=2))
    if dropped:
        print(f"\n# output omitted ({len(dropped):,} chars, "
              f"~{len(dropped)//4:,} tokens) -- om_state.py output <id>",
              file=sys.stderr)


def cmd_output(state: dict, args: argparse.Namespace) -> None:
    text = find_task(state, args.task_id).get("output")
    if not text:
        sys.exit("that task recorded no output")
    print(text if args.full else text[: args.chars])
    if not args.full and len(text) > args.chars:
        print(f"\n# truncated at {args.chars:,} of {len(text):,} chars; "
              "--full for all", file=sys.stderr)


def cmd_undeclared(state: dict, _args: argparse.Namespace) -> None:
    """Teams with a task in the record that the registry does not declare."""
    declared = declared_teams()
    observed = {team_of(t) for t in state["tasks"]} - {""}
    undeclared = sorted(observed - declared)
    if not undeclared:
        print("every observed team is declared")
        return
    for team in undeclared:
        rows = [t for t in state["tasks"] if team_of(t) == team]
        runtimes = sorted({r.get("execution_reference") for r in rows
                           if r.get("execution_reference")})
        print(f"{team}: {len(rows)} task(s), runtimes {runtimes or 'none'}")
    sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("summary").set_defaults(func=cmd_summary)

    team = sub.add_parser("team")
    team.add_argument("team")
    team.add_argument("--status")
    team.add_argument("--limit", type=int, default=20)
    team.set_defaults(func=cmd_team)

    status = sub.add_parser("status")
    status.add_argument("status")
    status.add_argument("--limit", type=int, default=20)
    status.set_defaults(func=cmd_status)

    task = sub.add_parser("task")
    task.add_argument("task_id")
    task.set_defaults(func=cmd_task)

    output = sub.add_parser("output")
    output.add_argument("task_id")
    output.add_argument("--chars", type=int, default=4000)
    output.add_argument("--full", action="store_true")
    output.set_defaults(func=cmd_output)

    sub.add_parser("undeclared").set_defaults(func=cmd_undeclared)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    args.func(load(), args)


if __name__ == "__main__":
    main()
