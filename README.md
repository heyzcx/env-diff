# env-diff

Compare two `.env` files and report which keys are missing or extra —
handy for checking a real `.env` against `.env.example` before deploying.

Zero dependencies, Python 3.8+.

## Install

```bash
git clone https://github.com/heyzcx/env-diff.git
cd env-diff
```

No installation step needed; run the script directly.

## Usage

```bash
# Compare keys only
python3 env_diff.py .env.example .env

# Also flag keys whose values differ (values are shown masked, never in full)
python3 env_diff.py .env.example .env --values

# Machine-readable output for CI
python3 env_diff.py .env.example .env --json
```

Exit code: `0` when both files define the same keys (and, with
`--values`, the same values), `1` when they differ, `2` on file errors —
so it drops straight into a CI check or a deploy script.

## Example

```text
$ python3 env_diff.py .env.example .env
Only in .env.example:
  - DATABASE_URL
Only in .env:
  + DEBUG
```

## Parsing rules

- Blank lines and `#` comments are ignored.
- An optional `export ` prefix is accepted.
- Single- or double-quoted values are unquoted.
- Duplicate keys warn on stderr; the last value wins.
- Lines without `=` warn on stderr and are skipped.
