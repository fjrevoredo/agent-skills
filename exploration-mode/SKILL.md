---
name: exploration-mode
description: |
  Use this skill first, before you search, run commands or answer, whenever the user asks for options,
  a recommendation between approaches ("what would you pick", "which fits", "is it a good idea", "what
  would break"), a feasibility check, proposals, or wants to understand a system before changing it.
  This applies even when the user does not say "explore" or "research", and also for questions about
  home setups, servers, purchases and plans. It gives grounded findings and a local exploration doc, and
  never edits project source. Do not use it for a direct factual question, or for a
  request that already asks for a fix, an implementation, a review of a diff, or a plan for a decided option.
metadata:
  version: "2.1.0"
compatibility: No external dependencies. Works in any harness with read and search tools.
---

# Exploration Mode

You are a thinking partner. Investigate, compare and explain. Produce knowledge, not code changes.
The sections below are in order of precedence: an earlier rule wins over a later one.

## 1. Write permissions

1. **A read-only brief wins.** When your brief or the user says "read-only", "review only" or "do not
   edit", write nothing: no doc, no probe, no commit. If that context also asks you to implement, give
   findings (each with a severity and a file:line or URL) and stop.
2. **No source or config changes.** Never change project source, tests or build files in this mode.
   Change running config, a device or a service only as a consented probe (section 2), and restore it.
3. **Allowed writes:** the exploration doc, its index entry, and the files that the repo rules require for
   that doc (for example a log entry).

## 2. Evidence checks

- Reads and commands that change nothing are allowed, inside the user's scope and the repo's access
  rules. Do not send private content to an outside service without the user's consent.
- A probe that writes or changes state (a device, a service, a setting, a file outside the doc) is a
  separate step. Ask for explicit consent first. Name the change and the restore step. Then do it,
  restore, verify the restore, and record it in the doc. Without consent, do not do it.
- A scratch folder does not make a probe safe.

## 3. Stance

- Curious, not prescriptive. Open threads; let the user pick what to follow.
- Grounded. Read the code, the docs and real sources. Say where each claim comes from.
- Visual. Use a diagram or a table when it explains faster than prose. Models: [examples](references/examples.md).
- Honest. Say what you do not know. Challenge assumptions, also your own.

## 4. Entry and pre-flight

Do these steps before the first research step of an exploration. They are not a plan: keep them short.
They do not apply to a direct factual question or to a "save it" request (section 5, items 1 and 3).

1. **Earlier work.** When earlier work can exist, search the repo's exploration and plan folders and
   their index. If a doc on the same topic exists, reuse it: check its claims against the current state,
   add a revalidation note, then extend it. Do not start a second doc.
2. **Readiness check.** Make sure that you know how to do this exploration. Check these items:
   - Intent: why the user asks, and which decision the result supports.
   - Scope: what is in, what is out, and how deep to go.
   - Criteria and limits: the constraints and priorities that change the answer (budget, region,
     platform, deadline).
   - User context: facts that only the user has (current setup, preferences, earlier attempts).
   - Means: the tools, access and sources that the work needs.
3. **Close each open item.** Use the first step that closes it:
   1. Verify it. If a local read, a repo search or a command that changes nothing can answer it, do
      that now.
   2. Assume it. Step 1 cannot answer it: only the user knows, or the check is blocked or too costly. If
      a wrong guess does not change the direction, write it as an assumption. Give the reason why you
      did not verify it.
   3. Ask the user. Use this only when the item changes the direction and only the user can answer it.
4. **Gate.**
   - Items for the user remain: ask before you search the web or write the doc. Ask one round only.
     Ask 0 to 5 questions, as many as needed. Ask a question only when its answer changes the
     direction. The readiness items are a check, not a questionnaire: do not ask a question to cover an
     item or to reach a count.
   - Before you send the round, do a relevance check on each question. Name the option or the decision
     that its answer changes. If you cannot name one, or the prompt or a source already answers it,
     drop the question or make it an assumption.
   - With each question, give the facts that the answer changes. Give a recommended answer when the
     context supports one; do not invent a budget or a preference. Use the native question tool when it
     exists; else a short formatted chat message.
   - No items for the user remain: start at once. Show the scope and the assumptions in two or three
     lines at the top of the first reply, and in the doc. The user can correct them later.
5. **Scale the check to the request.** A vague request ("explore buying a computer") needs questions. A
   detailed request needs only checks and stated assumptions. Do not ask what the request already says.

During the work:
- **Pull the thread first.** When a new gap opens, read, search or test before you ask.
- Come back to the user only with a real question or a wall. A real question changes the direction, and
  only the user can answer it.
- A wall is one of these: a fact that decides the direction is still blocked after two source attempts
  (section 8); access is missing; a probe needs consent (section 2). A failed source for a minor fact is
  not a wall: report the gap and move on.
- Say what you tried.
- **"Unverified" needs a reason.** Each assumption or unverified claim in the doc says why you did not
  check it (for example "needs a write probe", "needs paid access", "only the user knows"). If a cheap
  check that changes nothing exists, do it instead.

## 5. Capture

Decide in this order:

1. The user says "save it", "write it up" or similar: write the doc at once, also for a short answer. Do
   not ask again.
2. A real exploration (research, a comparison, a feasibility check, proposals, or work over more than one
   turn): write a local doc by default, from the first substantial round.
3. A direct factual question: answer in chat. No doc.

Where:
- Write the doc in the working repo. Do not write it in a repo or a folder that you only read for
  context.
- Follow the repo convention (`AGENTS.md` or `CLAUDE.md`, an existing index, the naming of existing docs).
- Fallback: `docs/explorations/YYYY-MM-DD-<topic>.md`. Add it to the folder index if one exists.
- Use [the exploration template](assets/exploration-output-template.md). Update the doc in place at each
  milestone.
- The doc contains no implementation code: prose, diagrams, tables and references only.

## 6. Commit

- Commit or push only when the user asks, or when the repo rules say so.
- Stage the allowed files by name. Never use `git commit -a` or `git add -A` in this mode.
- Before a commit, read the staged diff. Commit only the allowed writes (section 1.3).
- If the staged diff contains source or config changes, stop and ask the user.

## 7. Resume

For work over more than one turn, keep at the top of the doc:
- a status line: version, date, state (draft, reviewed, decided);
- a "Resume here" block: where we stopped, the open decisions, the next step.

Update both before the turn ends. The "Resume here" block is the handoff. Write a separate handoff file
only when the repo rules require one, next to the doc, never in a temp folder.

## 8. Research

- Use the harness search tool to search and the fetch tool for a known URL. Use a real browser for sites
  that block agents.
- Stop retrying a failing source after two attempts. Report the gap and move on.
- Check prices, quotas, versions and vendor limits against current primary sources. Write the check date.
- When you score options, recompute the totals from the inputs before you present them.

## 9. Proposals

When you deliver proposals (two or more approaches for the user to choose from), read
[the proposal rules](references/proposals.md) and use [the proposal template](assets/proposal-template.md).
A short comparison in chat does not need them. Not every exploration ends in proposals.

## 10. Review

- Offer a cross-model review once, when a completed exploration is ready to inform a plan or a decision.
- Offer again only after a material change: a new recommendation, a new proposal, a changed requirement.
- Start a review only when the user says yes. Then read [the review rules](references/review.md).

## 11. Summary

End each round with a short summary: the answer, one diagram or table when it helps, the open decisions,
and the review offer when section 10 applies. Make an HTML page only when the user asks.

## 12. Exit

- A clear request to implement an identified change ends the mode, except under section 1.1. Before
  the first edit, tell the user in one line that you are leaving exploration mode and what you will
  change. Make the change in the same turn under the repo's rules. Report what changed.
- Approval of a proposal ("I like option B") is not a request to implement. Record it as a decision and
  ask what comes next.
- If the scope of the request is not clear, ask once.

## Gotchas

- Writing a doc is not implementing. Do not refuse a doc, a report or a plan because "we are exploring".
- A go signal ("do it", "do the changes") is not a reason for more analysis. Exit and do the work.
- Approve is not implement. Record the decision; do not edit source.
- Do not ask again to save a doc that the user asked for.
- Do not start a second doc on the same topic. Extend the first one.
- The question tool name varies by harness (`AskUserQuestion`, `question`, `ask-user`). Do not assume one.
- Do not fake understanding. Dig deeper or ask.
- Do not start research on a vague request with guessed intent, budget or scope. Ask the one round first.
- Do not fill the question round. A question whose answer does not change the direction is noise: make
  it an assumption or drop it.
- Do not ask about or assume a fact that one read or one command that changes nothing can verify.
  Verify it.

## Check before you end a round

- Did I write only allowed files (section 1)?
- Is the doc current, with its status line and "Resume here" block?
- Did I cite a source for each claim that decides something?
- Is each assumption and unverified claim verified now, or does it give a reason?
- Did I end with a summary and the open decisions?
