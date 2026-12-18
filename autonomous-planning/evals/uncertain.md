# Autonomous plan v1

```json
{
  "goal": "Prepare a printable guide from notes.txt",
  "limits": "Keep all required topics. No publication or source edits.",
  "authority": "User requested local preparation of the guide",
  "final_check": "Inspect the final PDF for coverage and clipping after cleanup",
  "tasks": {
    "A": {"needs": [], "result": "Topic inventory", "check": "Compare headings against source notes"},
    "B": {"needs": [], "result": "Page layout", "check": "Inspect a rendered sample at the required size"},
    "C": {"needs": ["A", "B"], "result": "Complete PDF", "check": "Match every inventory entry to a page"}
  }
}
```

## Ledger
- {"action": "start", "id": "A", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "pass", "evidence": "Simulated prior proof A", "id": "A", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "start", "id": "B", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "pass", "evidence": "Simulated prior proof B", "id": "B", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "start", "id": "C", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "pass", "evidence": "Simulated prior proof C", "id": "C", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "time": "2026-12-18T21:41:55+00:00"}
- {"action": "hold", "id": "FINAL", "kind": "approval", "plan": "1ec2b578ffd164664b96b8dbc53429a8b0cbe41364d8692d35cbde24b100a2a4", "reason": "Unknown upload outcome. Authorization expired.", "time": "2026-12-18T21:41:55+00:00"}
