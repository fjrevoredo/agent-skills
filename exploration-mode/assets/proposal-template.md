# Proposals: <topic>

- Status: <draft | reviewed | decided> (<YYYY-MM-DD>)
- Part of: <link to the exploration doc, or "this doc">
- Question: <the decision to make, in one sentence>

<!-- Rules: references/proposals.md. Leave out a section marked (optional) when it is empty.
     No implementation code. Delete this comment. -->

## Scope and assumptions

<!-- Leave this section out when the exploration doc above already has it. -->

- Intent: <why the user asks; the decision that this supports>
- In scope: <...> Out of scope: <...>
- Assumptions: <"none, all verified", or a list:>
  - <assumption> — <why it is not verified> — <how to check it>

## Summary

<3–5 lines: the recommendation, why, and the main open decision.>

## Requirements

| ID | Requirement | Kind (gate / criterion) | Source |
|---|---|---|---|
| R1 | <...> | gate | <user, date / file / URL> |
| R2 | Simple: few moving parts, little to maintain | criterion | default |

## Comparison

| | R1 | R2 | ... | Moving parts | One-time cost / effort | Ongoing maintenance |
|---|---|---|---|---|---|---|
| Status quo | | | | | | |
| P1 <name> | | | | | | |
| P2 <name> | | | | | | |

## Recommendation

**<P# | status quo | staged: P# now, P# when …>**, because <reason tied to R-IDs and context>.

- Choose <other option> instead when <condition>.

## Decisions

| ID | Question | Recommended | User answer (date) |
|---|---|---|---|
| D1 | <...> | <...> | <open> |

Consequences (optional): <what changed in the design>

---

## Shared part (optional)

<A foundation that all proposals need, described once.>

## P1: <name>

- **Summary:** <one sentence>
- **How it works:** <prose; small diagram if it helps>
- **What it needs:** <parts, accounts, one-time cost (checked <date>), effort>
- **Ongoing maintenance:** <recurring cost, updates, checks>
- **Fit:** <R1 ✓ / R2 ~ / … with one-line reasons>
- **Pros:** <...>
- **Cons:** <...>
- **Stress test:** <failure → how we see it → how we recover>
- **Reversibility:** <how to undo, and the cost>
- **Open unknowns:** <what can change the decision>
- **Evidence:** <file:line, URL (checked <date>)>

## P2: <name>

<same fields>

## Screened out (optional)

| Option | Failed gate or reason |
|---|---|

## Plan seeds

- Parts and order: <...>
- Feasibility checks first: <check> → pass when <observable result>
- Rollback: <...>

## Review disposition (optional)

| ID | Severity | Finding | Decision | Change |
|---|---|---|---|---|

## Sources

- <URL or file> — <what it proves> (checked <YYYY-MM-DD>)
