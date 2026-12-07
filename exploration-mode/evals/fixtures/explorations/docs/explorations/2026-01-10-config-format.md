# Exploration: config file format

- Status: v1, draft (2026-01-10)
- Question: TOML or YAML for the envtrack config file?

## Resume here

- Where we stopped: TOML and YAML compared on readability.
- Open decisions: D1 (format).
- Next step: compare TOML and YAML on comment support and parser size.

## Findings

- The config has about 20 keys and 2 levels of nesting (facts.md).
- Python 3.11+ ships a TOML reader in the standard library (facts.md).

## Decisions

| ID | Question | Recommended | User answer (date) |
|---|---|---|---|
| D1 | TOML or YAML? | TOML | open |
