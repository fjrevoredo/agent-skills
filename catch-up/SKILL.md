---
name: catch-up
description: Resume an old work thread and assess whether to continue or drop it.
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Catch Up

Get the user back into flow on an old thread with minimal cognitive load, or
clear it out if the work is no longer needed.

Follow the repository's rules for fetching, rebasing, pushing, and external
writes. Never merge a PR as part of Catch Up.

## 1. Check if the work is still needed

Fetch latest `origin` and verify against live GitHub and the current default
branch:

- Was our PR already merged or closed?
- Does the problem still exist on the default branch (not fixed, removed, or
  obsoleted by newer architecture)?
- Is it still significant enough to deserve the user's attention?

Choose **DROP** only when the evidence is clear. Choose **CONTINUE** when the
work is still needed or when dropping is a borderline call.

## 2A. DROP — close, clean up, settle

List the PRs and issues to close, the resources to clean up, and whether to
settle the thread. Ask for explicit approval before taking those actions.
If approval covers only some actions, do only those actions.

1. **Close:** Close this thread's approved PRs and obsolete issues. Give a
   one-line reason in the receipt.
2. **Clean up:** Stop approved task-started processes and resources (dev servers,
   watchers, tunnels, preview processes, temp databases/branches) strictly by
   recorded handle (task ID, PID after checking its command line, DB/branch
   name) — never by port, process name, or pattern. Leave shared data,
   unhandled items, and user-owned dirty worktree files untouched and note
   them. In T3 Code, call `unwatch_pull_request` if watching.
3. **Settle:** When approved, and after all required closures and cleanup succeed, call `t3_thread_organize` with `settle` as your last tool call in T3 Code. Then post a brief receipt. On any failure, report the blocker and leave the thread unsettled.

## 2B. CONTINUE — modernize and ELI5

1. **Modernize:**
   - For a PR, read [Modernize](../modernize/SKILL.md) and use its intent and
     drift checks. If it is unavailable, use the checks below. Follow the
     target repository's rules and obtain authorization for any rebase or
     push of the named branch unless already given.
   - Check base-branch changes since divergence for conceptual conflicts
     (changed APIs, invariants, or deleted/moved paths) — a clean rebase does
     not prove the implementation still fits.
   - If the goal still holds but the implementation no longer fits, stop before
     pushing and note the smallest credible rewrite in the ELI5.
   - Otherwise rebase onto the freshly fetched base (use a disposable worktree
     if the active one has uncommitted user edits), verify intent with
     `git range-diff`, run focused checks for the touched area, and push with
     `--force-with-lease` against the pre-rebase head SHA.
   - With no PR yet, rebase a clean local branch onto latest base and leave
     dirty edits untouched.
2. **ELI5:** Leave the thread unsettled and summarize in plain English so the
   user can scan it in 15 seconds (no commit logs or diff play-by-play):
   - **What this is:** one sentence on the problem and why it still matters.
   - **Where it's at:** PR/issue link, what's built, rebase/rework status, and
     live CI/review state.
   - **What's left:** 1–3 bullets on actual blockers or remaining work.
   - **Next step:** one concrete action or single decision, recommendation
     first.
