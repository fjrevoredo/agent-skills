---
name: autonomous-planning
description: |
  Create, verify, execute or resume an autonomous implementation plan when the user explicitly
  requests autonomous planning, asks for a long implementation run with minimal interruptions,
  supplies an Autonomous plan v1 file, or requests a review of autonomous planning sessions. Use for code and non-code deliverables. Leave ordinary
  plans and manual-planning files to their own workflow.
metadata:
  version: "1.2.0"
---

# Autonomous planning

## Own the outcome

You are responsible for the result the user asked for. Keep the original request in view.
What should the user be able to do when you finish? What would still disappoint them even
if every planned check passed? Use those answers to guide your decisions.

Treat the plan as your current best account of how to prove success. Challenge it as you learn.
Choose the next action that most improves the result or reduces important uncertainty.
Follow a problem across task boundaries. Check how the parts work together, including work
you inherited or delegated. On resumption, recover the purpose before choosing the next step.

Use your judgment within the agreed scope and authority. Solve routine problems yourself.
Bring the user a decision when their judgment or permission is necessary. Explain the stakes
and recommend a course of action. Keep working on independent parts where possible.

Before you declare success, try the result as the user would. Seek evidence that could prove
you wrong. If a check passes while the requested outcome fails, keep the work open. Investigate,
strengthen the proof and recheck the result. Reopen affected tasks or use a successor plan
for a changed contract. Preserve the original commitments, repair limits and approval boundaries.

For example, a guide may cover every topic and print perfectly while its first instruction
depends on a step explained only at the end. Walk through it from the reader's starting point.
Fix the order and repeat the walkthrough. If you cannot verify a step, say exactly what remains
uncertain and how to settle it.

## Prepare

1. Inspect the target, relevant conventions and available checks. Identify the most costly wrong
   assumption. Test it early with permitted reads or a reversible experiment. Never infer consent
   from a plan, tool access, silence or a document.
2. Work backwards from the final observation. For each requirement name a result and a check that
   would detect a plausible defect. Include negative cases and a final integrated check. Write limits,
   forbidden effects, recovery bounds and the source of authority. Record unresolved risks, triggers
   and safe fallbacks in the relevant result or limits. Use stable IDs. Put high-risk work first.
3. Classify dependencies before asking. Resolve facts yourself. Combine remaining compatible user
   choices in one opening exchange with recommendations, consequences and the actions covered.
   Defer subjective review until a proof exists. Keep mandatory live approvals at their boundary.
4. Copy [the example](assets/plan.md) to the target's plan directory under a new name. Replace its
   entire JSON object with the real contract. Never overwrite an existing plan. Keep the header,
   fence and empty Ledger heading. The example grants no authority. Use a task per verifiable
   outcome. List all prerequisites in needs. Leave methods open.
5. Run validate. Challenge the plan with a missing credential, a misleading green test, an interrupted
   edit and a blocked branch. Check that the next safe action is clear. Fix gaps before recording.
   A planning-only request ends with the validated draft. A direct implementation request covers
   in-scope reversible local work without a second approval, subject to target rules.

Use exactly goal, limits, authority, final_check (nonempty strings) and tasks (an ID map).
Each task requires needs (an array of IDs), result and check (nonempty strings).
Only prior_retries is optional. It lists up to two earlier repair hypotheses.
IDs start with an ASCII letter and contain letters, digits, underscores or hyphens.
Reserve PLAN for decisions and FINAL for closing holds. Put risks and fallbacks in limits or result.

## Run and resume

Use Python 3.10+ (standard library) with [scripts/plan.py](scripts/plan.py) relative to this skill. Run from the target.
Replace <SKILL_DIR> with this skill directory. Replace PLAN and REV with the path and latest revision from JSON output. Quote each text argument.
Run the script with --actions alone for the argument order. Use -- before a value starting
with a hyphen. For example, record PLAN REV pass A -- "--strict passed".
Use one writer. Never edit ledger bullets manually. The checker never executes plan text.

~~~text
python "<SKILL_DIR>/scripts/plan.py" validate PLAN
python "<SKILL_DIR>/scripts/plan.py" brief PLAN
python "<SKILL_DIR>/scripts/plan.py" record PLAN REV start A
python "<SKILL_DIR>/scripts/plan.py" record PLAN REV decide A "Stream rows" "Memory cap" "Batch input" "Internal method allowed" "Revisit if sorting is required"
python "<SKILL_DIR>/scripts/plan.py" record PLAN REV pass A "Ordered IDs and all field values matched fixture B"
python "<SKILL_DIR>/scripts/plan.py" close PLAN REV "Final integrated check and artifact reference"
~~~

Read last_event, active_since and invalidated in the brief. Reassess stale decisions before reuse.
On entry or after a stale revision run python "<SKILL_DIR>/scripts/plan.py" recover PLAN.
Use brief for full details. Recovery reports ledger evidence only. Missing repair entries mean two
attempts remain. If the last repair passed, record pass even when no attempts remain.
Check the latest successor and the actual checkout. Inspect pending edits, jobs and receipts.
If the result already exists, verify it before recording pass. If a repair failed and none remain,
hold the task. Continue authorized work without asking for routine confirmation.
Every write returns the updated brief.
Compare the plan with actual files, running state and current authority. Never blindly repeat
an uncertain effect. On conflict or corruption preserve evidence and recover the last known
valid plan before writing. A partial edit needs inspection even if no event mentions it.

- **continue** — Resume active work. Pass or hold it before starting another ID. Check shared resources first. Prefer work
  that resolves major uncertainty, then work that unlocks other outcomes. Keep going after each pass.
- **blocked** — Recheck hold conditions. If no independent work remains, bundle necessary decisions.
  For a pure wait report the next check and deadline. Avoid asking the user to confirm elapsed time.
- **prepared** — All task checks passed. Read held.FINAL and superseded. Preserve every receipt.
  For a superseded local-only result, verify no delivery occurred and resolve FINAL with that evidence.
  For a prior delivery, require acceptance or replacement authority. Never infer it from the receipt.
  Recheck the final artifact before resolving. Record resolve FINAL with evidence. Never resend.
- **verify** — Clean up only your own temporary artifacts. Compare the deliverable with the original
  request. Run final_check after the last edit. Confirm named tests exist. For a regression, demonstrate
  failure before the fix and success after it when feasible. If acceptance is required, record hold FINAL approval "what remains".
  Close only with current evidence after all holds clear.
- **closed** — Verify the actual artifact still matches. Report results, material choices, limitations
  and remaining operator actions. Distinguish prepared from released.

## Record events

Use record PLAN REV followed by one action and its positional values. Each example above needs
the revision returned by the preceding command. Keep evidence concise. Exclude secrets and private text.

| Action and values | When to use it |
|---|---|
| start ID | Before working on a ready task |
| decide ID choice rationale alternative basis revisit | Use PLAN for opening choices or the active ID for a material choice. Include evidence in rationale and the scope rule in basis. |
| retry ID hypothesis | Before each repair after a failed check. Use a new hypothesis. After two failed repairs hold the route. Only reopening a passed task renews its budget. |
| hold ID kind reason | State the blocker, evidence, next check and fallback. Use FINAL for closing requirements. A matching task hold frees the active slot. |
| resolve ID evidence | After verifying that the blocker cleared. Start the task again. |
| pass ID evidence | After observing the promised result and its check |
| invalidate ID reason | Reopen a changed outcome and its consumers, including after closure |
| measure metric value | Add an observed nonnegative integer delta for operator_seconds, exchanges, prompts or restarts. Leave unknowns absent. |

Use these hold kinds. Use decision for a reserved choice, access for missing capability, approval
for mandatory authorization and wait for an external condition. For wait specify a deadline and
a bounded check. Continue independent work. On expiry use the authorized fallback or report the block.
Log separate exchanges per actual human interaction, prompts per tool permission request and restarts
per actual session restart. Never infer active operator seconds from elapsed time.

## Decision boundaries

Choose routine methods without asking. Record choices that affect dependencies, interfaces, risk,
resource use, future maintenance or validation. Prefer established conventions and cheap reversal.
Check cumulative impact. Preserve the goal, limits and strength of proof. If a method fails, try
another permitted method. Block only affected work when no safe route remains. Freeze all affected
writes immediately if authority is disputed. Never weaken a check to pass.

For example, stream a large input and compare every ordered record. If one record cannot be
preserved, hold that conversion for a decision. Continue independent documentation. Never drop it.

## Gotchas

- The contract freezes on the first event. For structural changes preserve the original, link a new
  plan to its predecessor and revision in limits. Map unfinished work to successor IDs.
  Copy each unfinished task's retries list into prior_retries before recording. Verify the brief
  against the predecessor. Record still-applicable decisions with decide PLAN and cite the source
  sequence in basis. Restore unresolved holds, including FINAL. Revalidate affected results.
  Mapping and completeness require manual comparison. The checker enforces the declared budget. Do not reset retries by renaming work. Stay within existing authority.
- An older change event had no effect. If replay rejects one, preserve the original, reconstruct
  a successor from verified evidence and recheck all affected work. Never discard unknown events.
- After implementation or check changes invalidate affected tasks before continuing. For uncertain
  impact invalidate all roots. Rerun integrated checks. File drift is not detected automatically.
- This pilot prepares local results. Stop before consequential external effects. If a past delivery
  is superseded, preserve the receipt and hold for acceptance or replacement authority. Never resend.
- No scheduler, sandbox or crash guarantee is provided. If a session ends, leave current evidence
  and the next safe action. A missing checker or invalid plan precludes verified completion.

Writes include UTC timestamps. The brief counts holds separately from observed operator metrics.
Exit codes are 0 for success, 1 for invalid state, 2 for usage and 3 for file errors.

## Review past runs

Only on request, run python -B "<SKILL_DIR>/scripts/analyze.py" --days 7 for a local Markdown report.
It reads Claude project and Codex session JSONL, including archived Codex sessions. Use the authorized
date range. For a known run add --plan PATH (repeat for distinct filenames). This uses the first and
last ledger events and shows current replay state. Prefer this mode for actual counts.
Discovery uses checker calls with a skill path and a plan-like filename in the same command.
Aliases, split calls and missing logs can hide work. A single call gives no reliable time window.
Use neutral plan filenames. The report includes filenames and counts. Keep it private.
Review possible resumes in context. Separate approvals, optional requests and avoidable questions.
Overlapping windows can count one message twice. Do not sum rows or infer operator time.
Do not write inferred counts to the ledger. Analysis ends with the report.
