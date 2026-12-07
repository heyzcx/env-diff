#!/usr/bin/env python3
"""Compare two .env files and report key differences.

Usage:
    python3 env_diff.py .env.example .env
    python3 env_diff.py .env.example .env --values   # also flag differing values (masked)
    python3 env_diff.py .env.example .env --json

Exit code is 0 when both files define exactly the same keys
(and, with --values, the same values), 1 otherwise, 2 on usage/IO errors.
Values are never printed in full; only a short masked preview is shown.
"""

import argparse
import json
import sys


def parse_env(path):
    """Parse a .env file into an ordered dict of key -> value.

    Handles blank lines, ``#`` comments, an optional ``export `` prefix,
    and single/double quoted values. Lines without ``=`` are ignored
    but reported via the returned warnings list.
    """
    entries = {}
    warnings = []
    with open(path, encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            if "=" not in line:
                warnings.append(f"{path}:{lineno}: no '=' in line, skipped")
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            if key in entries:
                warnings.append(f"{path}:{lineno}: duplicate key {key}, last value wins")
            entries[key] = value
    return entries, warnings


def mask(value):
    """Return a masked preview that never reveals the full value."""
    if not value:
        return "(empty)"
    if len(value) <= 4:
        return "****"
    return value[:2] + "****" + value[-2:]


def diff(left, right):
    """Return (only_left, only_right, changed) key lists, sorted."""
    only_left = sorted(set(left) - set(right))
    only_right = sorted(set(right) - set(left))
    changed = sorted(k for k in set(left) & set(right) if left[k] != right[k])
    return only_left, only_right, changed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compare two .env files and report key differences."
    )
    parser.add_argument("left", help="first .env file (e.g. .env.example)")
    parser.add_argument("right", help="second .env file (e.g. .env)")
    parser.add_argument(
        "--values",
        action="store_true",
        help="also report keys whose values differ (values shown masked)",
    )
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args(argv)

    try:
        left, left_warnings = parse_env(args.left)
        right, right_warnings = parse_env(args.right)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    only_left, only_right, changed = diff(left, right)
    warnings = left_warnings + right_warnings
    same = not only_left and not only_right and (not args.values or not changed)

    if args.json:
        payload = {
            "left": args.left,
            "right": args.right,
            "only_in_left": only_left,
            "only_in_right": only_right,
            "changed_values": changed if args.values else [],
            "warnings": warnings,
            "same": same,
        }
        print(json.dumps(payload, indent=2))
        return 0 if same else 1

    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if only_left:
        print(f"Only in {args.left}:")
        for key in only_left:
            print(f"  - {key}")
    if only_right:
        print(f"Only in {args.right}:")
        for key in only_right:
            print(f"  + {key}")
    if args.values and changed:
        print("Different values:")
        for key in changed:
            print(f"  ~ {key}: {mask(left[key])} -> {mask(right[key])}")
    if same:
        print(f"OK: {args.left} and {args.right} define the same keys"
              + (" and values." if args.values else "."))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
