"""Report local planning activity without printing transcript text."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re

from plan import parse, replay

CHECKER = re.compile(r"(?<![\w-])plan\.py\b", re.I)
NAME = re.compile(r"[\w.-]+(?:plan|autonomous)[\w.-]*\.md\b", re.I)
RESUME = re.compile(r"^(?:ok[, ]+|please )?(?:continue|resume|keep going|carry on)\b", re.I)
AUTO = ("<task-notification>", "Context handoff (", "<environment_context>", "<permissions", "<system-reminder>", "[Historical ",
        "[T3 Code:", "Delegated task finished", "Background command completed",
        "This session is being continued", "# AGENTS.md instructions", "<turn_aborted>")


def stamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("missing timezone")
    return dt.astimezone(timezone.utc)


def extract(row, claude):
    """Use one event stream per harness. Ignore mirrored messages and tool output."""
    if claude:
        if row.get("isMeta") or row.get("isCompactSummary"):
            return
        role = row.get("type")
        content = (row.get("message") or {}).get("content", [])
    else:
        if row.get("type") != "response_item":
            return
        item = row["payload"]
        if item.get("type") in ("function_call", "custom_tool_call"):
            yield "tool", item.get("arguments") or item.get("input", "")
            return
        role, content = item.get("role"), item.get("content") or []
    if isinstance(content, str):
        content = [{"type": "text", "text": content}]
    for part in content:
        if role == "assistant" and part.get("type") == "tool_use":
            data = part["input"]
            if "command" in data:
                yield "tool", data["command"]
        elif role == "user" and part.get("type") in ("text", "input_text"):
            text = part["text"].strip()
            if text and not text.startswith(AUTO):
                yield "user", text
                break


def scan(path, claude, cutoff, plans):
    messages, links = {}, {}
    errors = 0
    with path.open("rb") as stream:
        for line in stream:
            try:
                row = json.loads(line)
                for kind, value in extract(row, claude):
                    t = stamp(row["timestamp"])
                    if t < cutoff:
                        continue
                    if kind == "user":
                        key = row.get("uuid") or (row.get("payload") or {}).get("id") or t
                        messages[key] = (t, bool(RESUME.match(value)))
                    elif (not re.search(r"(?i)\b(?:Set-Content|Out-File)\s+.*?\.py\b", value) and "*** Begin Patch" not in value
                          and CHECKER.search(value) and re.search(r"autonomous-planning[/\\]+scripts", value)):
                        names = {name for name in plans if name in value}
                        if not plans:
                            names = set(NAME.findall(value))
                            names.discard("autonomous-planning.md")
                        if len(names) == 1:
                            links.setdefault(names.pop(), []).append(t)
            except (ValueError, KeyError, TypeError, AttributeError):
                errors += 1
    return links, messages, errors


def report(home, cutoff, plans):
    roots = [(".claude/projects", True), (".codex/sessions", False),
             (".codex/archived_sessions", False)]
    rows, seen = [], set()
    errors = missing = 0
    for root, claude in roots:
        folder = home / root
        if not folder.is_dir():
            missing += 1
            continue
        for path in sorted(folder.rglob("*.jsonl")):
            if "subagents" in path.parts or path.name in seen:
                continue
            try:
                if path.stat().st_mtime < cutoff.timestamp():
                    continue
                links, messages, bad = scan(path, claude, cutoff, plans)
            except OSError:
                errors += 1
                continue
            seen.add(path.name)
            errors += bad
            for name, times in links.items():
                start, end, state = plans.get(name, (min(times), max(times), "unknown"))
                if end < cutoff:
                    continue
                hits = [flag for t, flag in messages.values() if start <= t <= end]
                label = "Claude" if claude else "Codex"
                safe = re.sub(r"[^\w. -]", "_", name)
                counts = f"{len(hits)} | {sum(hits)}" if end > start else "? | ?"
                rows.append(f"| {label} | {safe} | {min(times).date()} | {counts} | {state} |")
    print("# Planning activity\n")
    print("One row per session and plan. Candidate messages can include unrelated work.")
    print("Window:", "first to last ledger event" if plans else "first to last matched checker call",
          "within the requested period. ? means insufficient evidence.")
    print(f"Unreadable records/files: {errors}. Missing roots: {missing}.\n")
    print("| Agent | Plan | First match (UTC) | User messages | Possible resumes | Ledger |")
    print("|---|---|---|---:|---:|---|")
    print("\n".join(sorted(rows)) if rows else "\nNo matched calls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--plan", type=Path, action="append", default=[])
    args = parser.parse_args()
    if not 1 <= args.days <= 36500:
        parser.error("days must be between 1 and 36500")
    plans = {}
    for path in args.plan:
        try:
            text = path.read_text(encoding="utf-8")
            state = replay(text)
            events = parse(text)[2]
            if not events or path.name in plans:
                parser.error("supply executed plans with distinct filenames")
            plans[path.name] = stamp(events[0]["time"]), stamp(events[-1]["time"]), state["state"]
        except (ValueError, OSError):
            parser.error("cannot read or replay supplied plan")
    report(Path.home(), datetime.now(timezone.utc) - timedelta(days=args.days), plans)


if __name__ == "__main__":
    main()
