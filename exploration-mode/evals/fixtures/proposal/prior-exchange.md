# Prior exchange (replay before the eval prompt)

User: Explore how long envtrack should cache the environment scan.

Assistant: I compared the status quo, P1 (raise cache_ttl_seconds in src/config.txt from 60 to 900) and
P2 (a file watcher). P1 meets the 15-minute limit with no new parts. I recommend P1. The details are in
docs/explorations/2026-02-03-cache-ttl.md. Open decision D1: P1 or P2?
