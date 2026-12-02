#!/usr/bin/env python3
"""Check a registered GitHub stack against the intended publication recorded by the run."""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import sys


def publication_table(repo, expected, stack):
    if not isinstance(expected, list) or not expected:
        raise ValueError("expected a nonempty, ordered list of pull requests")
    members = stack["pull_requests"]
    numbers = [row["number"] for row in expected]
    if any(type(n) is not int or n < 1 for n in numbers) or len(set(numbers)) != len(numbers):
        raise ValueError("expected unique positive pull request numbers")
    actual = [pr["number"] for pr in members]
    if actual != numbers:
        raise ValueError(f"stack membership or order changed: expected {numbers}, found {actual}")
    table = ["| Pull request | Base | Head | Commit | State |", "|---|---|---|---|---|"]
    for row, pr in zip(expected, members):
        number = row["number"]
        if not re.fullmatch(r"[0-9a-f]{40}", row["sha"]):
            raise ValueError(f"#{number}: expected a full commit hash")
        observed = {"base": pr["base"]["ref"], "head": pr["head"]["ref"], "sha": pr["head"]["sha"]}
        for key, value in observed.items():
            if row[key] != value:
                raise ValueError(f"#{number} {key}: expected {row[key]}, found {value}")
        state = "merged" if pr["merged_at"] else pr["state"]
        if state not in ("open", "merged"):
            raise ValueError(f"#{number}: {state} without merge")
        def branch(key):
            return '<code>' + html.escape(observed[key]).replace('|', '&#124;') + '</code>'
        url = f"https://github.com/{repo}/pull/{number}"
        table.append(f"| [#{number}]({url}) | {branch('base')} | {branch('head')} | `{row['sha']}` | {state} |")
    return "\n".join(table)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("repo", help="GitHub repository in OWNER/REPO form")
    args.add_argument("stack", type=int, help="registered stack number")
    args.add_argument("expected", type=Path, help="ordered JSON list with number, base, head and sha per member")
    options = args.parse_args()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", options.repo, re.ASCII) or options.stack < 1:
        args.error("expected OWNER/REPO and a positive stack number")
    try:
        expected = json.loads(options.expected.read_text())
        path = f"repos/{options.repo}/stacks/{options.stack}"
        payload = subprocess.check_output(["gh", "api", "--hostname", "github.com", path])
        print(publication_table(options.repo, expected, json.loads(payload)))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Stack verification failed: {error}")


if __name__ == "__main__":
    main()
