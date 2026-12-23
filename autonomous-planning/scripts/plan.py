# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Replay a single-writer autonomous plan. No commands from a plan are executed."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

HEADER = "# Autonomous plan v1\n\n```json\n"
LEDGER = "\n```\n\n## Ledger\n"
KINDS = {"decision", "access", "approval", "wait"}
FIELDS = {
    "start": "id", "pass": "id evidence", "retry": "id hypothesis",
    "hold": "id kind reason", "resolve": "id evidence",
    "invalidate": "id reason",
    "decide": "id choice rationale alternative basis revisit",
    "measure": "metric value", "close": "evidence",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def check_fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), f"expected fields: {names}")
    for key, value in obj.items():
        require(isinstance(value, str) and value.strip(), f"provide text for {key}")


def parse(text):
    if text.endswith(LEDGER.rstrip()):
        text += "\n"
    require(text.startswith(HEADER) and text.count(LEDGER) == 1, "use the autonomous v1 template")
    raw, tail = text[len(HEADER):].split(LEDGER)
    spec = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(spec, dict), "expected plan object")
    tasks = spec.pop("tasks", None)
    check_fields(spec, "goal limits authority final_check")
    require(isinstance(tasks, dict) and tasks, "provide tasks keyed by ID")
    remaining = set(tasks)
    for key, task in tasks.items():
        require(key not in ("FINAL", "PLAN") and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key) and isinstance(task, dict),
                f"invalid task {key}")
        deps = task.pop("needs", None)
        prior = task.pop("prior_retries", [])
        require(isinstance(prior, list) and len(prior) <= 2 and
                all(isinstance(h, str) and h.strip() for h in prior),
                f"{key}: prior_retries must list up to two hypotheses")
        check_fields(task, "result check")
        if prior:
            task["prior_retries"] = [h.strip().casefold() for h in prior]
        require(isinstance(deps, list) and all(isinstance(d, str) and d in tasks for d in deps),
                f"{key}: needs must list known IDs")
        task["needs"] = deps
    while remaining:
        roots = {k for k in remaining if remaining.isdisjoint(tasks[k]["needs"])}
        require(roots, "dependency cycle")
        remaining -= roots
    events = []
    for line in tail.splitlines():
        if line.strip():
            require(line.startswith("- "), "expected a ledger bullet")
            events.append(json.loads(line[2:], object_pairs_hook=unique))
    return spec, tasks, events, hashlib.sha256(raw.encode()).hexdigest()


def replay(text):
    spec, tasks, events, signature = parse(text)
    passed, held, metrics = {}, {}, {}
    tries = {k: list(t["prior_retries"]) for k, t in tasks.items() if "prior_retries" in t}
    invalidated, superseded = {}, []
    last = started = None
    holds = {}
    decisions = []
    active = closed = None
    for i, event in enumerate(events, 1):
        require(isinstance(event, dict), f"event {i}: expected object")
        action = event.get("action")
        require(isinstance(action, str) and action in FIELDS, f"event {i}: unknown action")
        check_fields(event, "action plan time " + FIELDS[action])
        require(event["plan"] == signature, "spec changed after recording. Restore it or create a successor plan")
        key = event.get("id")
        last = dict(action=action, id=key, time=event["time"], sequence=i)
        require(key is None or key in tasks or (key == "PLAN" and action == "decide")
                or (key == "FINAL" and action in ("hold", "resolve")), f"unknown task {key}")
        require(not closed or action in ("invalidate", "measure"), "closed. Invalidate affected work first")
        if action == "start":
            require(active is None, f"pass or hold active task {active} first")
            require(key not in held and key not in passed
                    and all(d in passed for d in tasks[key]["needs"]), f"{key} is not ready")
            active = key
            started = event["time"]
        elif action == "pass":
            require(active == key, "pass the active task only")
            passed[key] = event["evidence"]
            invalidated.pop(key, None)
            active = None
        elif action == "retry":
            history = tries.setdefault(key, [])
            h = event["hypothesis"].strip().casefold()
            require(active == key and len(history) < 2 and h not in history,
                    "need active task and new hypothesis within budget. Otherwise hold")
            history.append(h)
        elif action == "hold":
            require(key not in passed and key not in held and event["kind"] in KINDS,
                    "hold an unfinished task once with a valid kind")
            kind = event["kind"]
            holds[kind] = holds.get(kind, 0) + 1
            held[key] = [event["kind"], event["reason"]]
            if active == key:
                active = None
        elif action == "resolve":
            require(key in held, "resolve an existing hold")
            if key == "FINAL":
                require(len(passed) == len(tasks), "verify all tasks before final acceptance")
            del held[key]
        elif action == "invalidate":
            dirty = {key}
            while True:
                more = {k for k, t in tasks.items() if dirty.intersection(t["needs"])} - dirty
                if not more:
                    break
                dirty.update(more)
            for k in dirty:
                if k in passed:
                    tries.pop(k, None)
                passed.pop(k, None)
                invalidated[k] = event["reason"]
            for decision in decisions:
                if decision["id"] in dirty or decision["id"] == "PLAN":
                    decision["stale"] = True
            if closed:
                superseded.append(closed)
                held["FINAL"] = ["approval", "Check prior delivery before closing again"]
                holds["approval"] = holds.get("approval", 0) + 1
            if active in dirty:
                active = None
            closed = None
        elif action == "decide":
            require(active == key or key == "PLAN", "record against the active task or PLAN")
            decision = {k: event[k] for k in FIELDS[action].split()}
            decisions.append(dict(decision, sequence=i, time=event["time"], stale=False))
        elif action == "measure":
            metric = event["metric"]
            require(metric in ("operator_seconds", "prompts", "restarts", "exchanges")
                    and event["value"].isascii() and event["value"].isdigit(), "expected metric and nonnegative integer")
            metrics[metric] = metrics.get(metric, 0) + int(event["value"])
        elif action == "close":
            require(not held and len(passed) == len(tasks), "resolve holds, finish all tasks and verify the integrated result")
            closed = event["evidence"]
        else:
            raise ValueError(f"unhandled action {action}")
    ready = [] if active else [k for k, t in tasks.items() if k not in passed and k not in held
             and all(d in passed for d in t["needs"])]
    state = ("closed" if closed else "continue" if active or ready else
             "prepared" if "FINAL" in held and len(passed) == len(tasks) else
             "verify" if len(passed) == len(tasks) else "blocked")
    return dict(tasks=tasks, revision=hashlib.sha256(text.encode()).hexdigest()[:16], state=state,
                last_event=last, active_since=started if active else None,
                invalidated=invalidated, superseded=superseded,
                active=active, ready=ready, held=held, passed=passed, retries=tries,
                hold_counts=holds, decisions=decisions, measured=metrics, final=closed, **spec)


def recovery(state):
    """Describe the next check without asserting what happened outside the ledger."""
    focus = [state["active"]] if state["active"] else state["ready"]
    next_step = {
        "blocked": "Recheck holds. Resolve only with evidence.",
        "prepared": "Check prior receipts and FINAL. Do not repeat delivery.",
        "closed": "Stop. Reopen only if evidence changed.",
        "verify": "Run the integrated check before closure.",
        "continue": "Choose a ready task and record start before work.",
    }[state["state"]]
    if state["active"]:
        next_step = ("Inspect partial work and running jobs. Check the result before repeating "
                     "anything. If verified, record pass. Otherwise resume within budget or hold.")
    keys = ("revision", "state", "goal", "authority", "limits", "final_check", "active",
            "active_since", "last_event", "passed", "held", "invalidated", "superseded",
            "decisions", "final", "ready")
    return dict({k: state[k] for k in keys},
                preflight="Verify latest plan, checkout, current authority, changes and receipts. "
                          "Reassess stale decisions. Never repeat an uncertain effect.",
                next_step=next_step, checks={k: state["tasks"][k] for k in focus},
                repairs={k: dict(used=v, remaining=2-len(v))
                         for k, v in state["retries"].items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="Example: plan.py record plan.md REV start A")
    parser.add_argument("command", choices=["validate", "brief", "recover", "record", "close"])
    parser.add_argument("path", type=Path)
    parser.add_argument("revision", nargs="?", help="revision from brief for writes")
    parser.add_argument("fields", nargs="*", help="action and values for record, evidence for close")
    parser.add_argument("--actions", action="store_true", help="print field names only")
    if sys.argv[1:] == ["--actions"]:
        print(json.dumps(FIELDS))
        return
    args = parser.parse_args()
    if args.actions:
        print(json.dumps(FIELDS))
        return
    path = args.path
    text = path.read_text(encoding="utf-8")
    result = replay(text)
    if args.command in ("record", "close"):
        require(args.revision == result["revision"], "stale revision. Run brief again")
        values = args.fields.copy()
        action = "close" if args.command == "close" else (values.pop(0) if values else "")
        require(action in FIELDS and (action == "close") == (args.command == "close"), str(FIELDS))
        fields = FIELDS[action].split()
        require(len(fields) == len(values), f"expected {action} {FIELDS[action]}")
        event = dict(zip(fields, values), action=action, plan=parse(text)[3],
                     time=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        updated = text.rstrip("\n") + "\n- " + json.dumps(event, sort_keys=True) + "\n"
        result = replay(updated)
        require(not path.is_symlink(), "use the real plan path")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8", newline="\n") as tmp:
            tmp.write(updated)
        try:
            require(path.read_text(encoding="utf-8") == text, "plan changed. Run brief again")
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    else:
        require(args.revision is None, "read commands take only the plan path")
    if args.command == "recover":
        result = recovery(result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print(f"plan: {exc}", file=sys.stderr)
        sys.exit(3 if isinstance(exc, OSError) else 1)
