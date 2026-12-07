# Proposal rules

Read this file when you deliver proposals: two or more approaches for the user to choose from. A short
comparison in chat, an explanation or a root-cause analysis does not need it.

Use [the proposal template](../assets/proposal-template.md). When the proposals are part of an
exploration doc, their sections replace the "Options", "Recommended direction" and "Next steps" sections
of the exploration template. Keep the "Scope and assumptions" section. Keep one doc.

1. **How many.** Give 2–3 proposals by default, or the count the user asks for, up to the number of viable
   approaches. If fewer are viable, say so and why. Merge similar ones. Always add the **status quo**
   (keep the current setup) as a baseline. It can win.
2. **Requirements first.** Before the proposals, list the requirements with IDs (R1, R2 …): **gates**
   (must; a fail removes the option) and **criteria** (what "better" means). Take them from the user's
   words, the repo and the facts you found. Simplicity is always a criterion: count the moving parts
   (services, devices, accounts, scripts, schedules) and the new things to maintain. Ask the user when a
   gate is a guess.
3. **Screen out.** A proposal that fails a gate goes to "Screened out" with a one-line reason. Do not rank
   it.
4. **Same fields.** Give each proposal the fields of the template: summary, how it works, what it needs,
   ongoing maintenance, fit, pros, cons, stress test, reversibility, open unknowns, evidence.
5. **Stress test.** Give the most likely ways the proposal fails, how we see the failure, and how we
   recover: 2–3 cases, or one for a small proposal. When the user asks for a stress test, also test the
   recommendation against the worst case.
6. **Evidence.** Each fact that decides the ranking (price, quota, limit, version, support) has a primary
   source and a check date. Confirm a surprising fact with a second source.
7. **Compare in one table.** The status quo and the proposals are rows; the requirements are columns. Use
   ✓ / ~ / ✗ or a short value. Use weights and scores only when the user asks, or when the choice is close
   and the criteria clearly differ in importance. Then show the weights, the scores and the computation,
   and recompute the totals from the inputs.
8. **One recommendation.** Recommend one proposal, the status quo, or a staged choice ("P1 now, P2 when
   R3 becomes true"). Give the reason tied to the requirements and the context, and "choose another
   when …" for the main alternative. Mark judgment as judgment ("I recommend", "my estimate").
9. **Decisions.** End with the open decisions D1…Dn, each with a recommended answer. When the user
   answers, record the answer with the date, and the consequences when an answer changes the design.
   Approval of a proposal is a decision, not a request to implement.
10. **Plan seeds, no code.** For the recommended option, write the parts and their order, the feasibility
    checks to run first (each with an observable pass condition), and the rollback. Do not write the plan
    or the code here. A 1–3 line illustration (for example one setting name and value) is allowed when
    prose is unclear; mark it as an illustration.
11. **Order.** Put the decision page first (summary, requirements, comparison, recommendation,
    decisions) and the detail after it. Leave out empty sections. Offer a review when the proposals are
    ready to inform a decision ([review rules](review.md)).
