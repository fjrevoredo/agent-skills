---
name: autonomous-planning
description: |
  Create, verify, execute or resume an autonomous implementation plan when the user explicitly
  requests autonomous planning, asks for a long implementation run with minimal interruptions,
  or supplies an Autonomous plan v1 file. Use for code and non-code deliverables. Leave ordinary
  plans and manual-planning files to their own workflow.
metadata:
  version: "1.0.0"
---

# Autonomous planning

Fix the promised result and its acceptance checks. Adapt the method as evidence changes.
Aim for zero interruptions. Obey current instructions, target rules and tool permissions throughout.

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

## Run and resume

Use Python 3.10+ (standard library) with [scripts/plan.py](scripts/plan.py) relative to this skill. Run from the target.
Replace PLAN and REV with the path and latest revision from JSON output. Quote each text argument.
Use one writer. Never edit ledger bullets manually. The checker never executes plan text.

~~~text
python scripts/plan.py validate PLAN
python scripts/plan.py brief PLAN
python scripts/plan.py record PLAN REV start A
python scripts/plan.py record PLAN REV decide A "Stream rows" "Memory cap" "Batch input" "Internal method allowed" "Revisit if sorting is required"
python scripts/plan.py record PLAN REV pass A "Ordered IDs and all field values matched fixture B"
python scripts/plan.py close PLAN REV "Final integrated check and artifact reference"
~~~

Read brief on entry and after a stale revision. Every write returns the updated brief.
Compare the plan with actual files, running state and current authority. Never blindly repeat
an uncertain effect. On conflict or corruption preserve evidence and recover the last known
valid plan before writing. A partial edit needs inspection even if no event mentions it.

- **continue** — Resume active work or start a ready ID. Check shared resources first. Prefer work
  that resolves major uncertainty, then work that unlocks other outcomes. Keep going after each pass.
- **blocked** — Recheck hold conditions. If no independent work remains, bundle necessary decisions.
  For a pure wait report the next check and deadline. Avoid asking the user to confirm elapsed time.
- **verify** — Clean up only your own temporary artifacts. Compare the deliverable with the original
  request. Run final_check after the last edit. Confirm named tests exist. For a regression, demonstrate
  failure before the fix and success after it when feasible. Close only with current evidence.
- **closed** — Verify the actual artifact still matches. Report results, material choices, limitations
  and remaining operator actions. Distinguish prepared from released.

## Record events

Use record PLAN REV followed by one action and its positional values. Each example above needs
the revision returned by the preceding command. Keep evidence concise. Exclude secrets and private text.

| Action and values | When to use it |
|---|---|
| start ID | Before working on a ready task |
| decide ID choice rationale alternative basis revisit | Before dependent work relies on a material choice. Include evidence in rationale and the scope rule in basis. |
| retry ID hypothesis | Before each repair after a failed check. Use a new hypothesis. After two failed repairs hold the route. |
| hold ID kind reason | State the blocker, evidence, next check and fallback. Frees the active slot. |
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
  plan to its predecessor in limits, carry forward decisions and remaining budgets, and revalidate
  affected results. Do not reset retries by renaming work. Stay within existing authority.
- After implementation or check changes invalidate affected tasks before continuing. For uncertain
  impact invalidate all roots. Rerun integrated checks. File drift is not detected automatically.
- This pilot prepares local results. Stop before consequential external effects. If a past delivery
  is superseded, preserve the receipt and hold for acceptance or replacement authority. Never resend.
- No scheduler, sandbox or crash guarantee is provided. If a session ends, leave current evidence
  and the next safe action. A missing checker or invalid plan precludes verified completion.

Writes include UTC timestamps. The brief counts holds separately from observed operator metrics.
Exit codes are 0 for success, 1 for invalid state, 2 for usage and 3 for file errors.
