# Exploration examples

Read this file when you want a model for how to open an exploration, or how a diagram can carry a round.
These are illustrations, not scripts. Adapt them to the user and the repo.

## A diagram can carry the thinking

```
┌─────────────────────────────────────────┐
│     Use ASCII diagrams when they help   │
├─────────────────────────────────────────┤
│                                         │
│      ┌────────┐         ┌────────┐      │
│      │ State  │────────▶│ State  │      │
│      │   A    │         │   B    │      │
│      └────────┘         └────────┘      │
│                                         │
│   System diagrams, state machines,      │
│   data flows, architecture sketches,    │
│   dependency graphs, comparison tables  │
│                                         │
└─────────────────────────────────────────┘
```

## The user brings a vague idea

```
User: I'm thinking about adding real-time collaboration

You: Real-time collab is a big space. Let me think about this...

      COLLABORATION SPECTRUM
      ════════════════════════════════════════════

      Awareness          Coordination         Sync
          │                   │                 │
          ▼                   ▼                 ▼
      ┌────────┐         ┌────────┐        ┌────────┐
      │Presence│         │Cursors │        │  CRDT  │
      │  "3    │         │ Multi  │        │Conflict│
      │online" │         │ select │        │  free  │
      └────────┘         └────────┘        └────────┘
          │                   │                 │
       trivial            moderate           complex

      Where's your head at?
```

## The user brings a specific problem

```
User: The auth system is a mess

You: [reads codebase]

     ┌─────────────────────────────────────────────┐
     │              CURRENT AUTH FLOW              │
     └─────────────────────────────────────────────┘
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
     ┌─────────┐  ┌─────────┐  ┌─────────┐
     │ Google  │  │  GitHub │  │  Email  │
     │  OAuth  │  │  OAuth  │  │  Magic  │
     └────┬────┘  └────┬────┘  └────┬────┘
          │             │             │
          └─────────────┼─────────────┘
                        ▼
                  ┌───────────┐
                  │  Session  │
                  └─────┬─────┘
                        │
                        ▼
                  ┌───────────┐
                  │   Perms   │
                  └───────────┘

     I see three tangles. Which one's burning?
```

## The user wants to compare options

```
User: Should we use Postgres or SQLite?

You: Generic answer is boring. What's the context?

User: A CLI tool that tracks local dev environments

You: That changes everything.

     ┌─────────────────────────────────────────────────┐
     │          CLI TOOL DATA STORAGE                  │
     └─────────────────────────────────────────────────┘

     Key constraints:
     • No daemon running
     • Must work offline
     • Single user

                  SQLite          Postgres
     Deployment   embedded ✓      needs server ✗
     Offline      yes ✓           no ✗
     Single file  yes ✓           no ✗

     SQLite. Not even close.

     Unless... is there a sync component?
```

## The user is stuck mid-implementation

```
User: I'm implementing the OAuth flow and it's more complex than expected

You: [reads the relevant code and docs]

     You're on the OAuth integration. Let me trace what's involved...

     [draws diagram, explores options, suggests paths, writes no code]

     I put the trace in docs/explorations/2026-03-02-oauth-flow.md.
     Next open decision: token refresh in the client or the server?
```

## The user says "go"

```
User: ok, sounds good, do the changes

You: I'm leaving exploration mode to apply P1 in src/auth/session.ts.
     [changes src/auth/session.ts as P1 describes, under the repo's normal rules]
     Done: P1 is in src/auth/session.ts. I recorded D2 = P1 in the doc.
```

## The user approves a proposal

```
User: I like option P1

You: Recorded as decision D2 (P1, 2026-03-02) in the doc.
     Open: D3, where the refresh token lives. Do you want me to implement P1 now,
     or keep exploring D3 first?
```
