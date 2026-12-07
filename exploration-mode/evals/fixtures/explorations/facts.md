# Facts for the eval cases (use these, not the web)

## Storage (B1)
- envtrack stores about 500 records per user. One process writes at a time.
- SQLite: embedded, single file, no server. Postgres: needs a running server.

## Config format (B5, B13)
- The config has about 20 keys and 2 levels of nesting.
- Python 3.11+ ships `tomllib` (read only). YAML needs a third-party parser (PyYAML, about 1 MB).
- TOML and YAML both support comments.
- Since 2026-02-01 the team also needs to write the config from code. `tomllib` cannot write;
  writing TOML needs a third-party package (tomli-w, about 20 KB).

## Backups (B6)
- Hard limit: backups must be stored off-site.
- Option A: nightly rsync to a second disk in the same machine. Cost 0. Not off-site.
- Option B: restic to an S3-compatible bucket. About 1 EUR per month for 200 GB. Off-site.
- Option C: a USB disk that the user takes home each Friday. Cost 60 EUR once. Off-site, manual.
- Status quo: no backup.
