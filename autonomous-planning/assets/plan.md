# Autonomous plan v1

```json
{
  "goal": "Prepare a printable guide from supplied notes",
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
