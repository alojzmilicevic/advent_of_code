"""Start solutions. Each runs as its own process, from its day folder, so a
day's local imports (`from main_board import MainBoard`) work."""

from __future__ import annotations

import os
import subprocess
import sys

from common.layout import Layout, repo
from common.solution import ENV_PART, ENV_TEST_ONLY, EXIT_NO_TESTS

RULE = "=" * 60


def run_day(
    year: int,
    day: int,
    part: int | None = None,
    test_only: bool = False,
    layout: Layout = repo,
) -> int:
    """Run one day (or one part of it) and return its exit code. With
    test_only, only the examples in `tests` are checked: 0 = passed,
    EXIT_NO_TESTS = the day has no tests, anything else = failed."""
    script = layout.solution_file(year, day)
    if not script.exists():
        print(f"Error: no solution for {year} day {day} ({script} not found)")
        return 1

    env = {k: v for k, v in os.environ.items() if k not in (ENV_PART, ENV_TEST_ONLY)}
    if part is not None:
        env[ENV_PART] = str(part)
    if test_only:
        env[ENV_TEST_ONLY] = "1"

    sys.stdout.flush()  # keep our output ahead of the solution's when redirected
    return subprocess.run(
        [sys.executable, script.name], cwd=script.parent, env=env, check=False
    ).returncode


def run_year(year: int, layout: Layout = repo) -> int:
    """Run every solved day of a year. 1 if any day failed."""
    days = layout.solved_days(year)
    if not days:
        print(f"Error: no solutions found for {year}")
        return 1

    print(f"\n{RULE}\nRunning all solutions for year {year}\n{RULE}")
    failed = []
    for day in days:
        print(f"\nDay {day:>2}:\n{'-' * 60}")
        if run_day(year, day, layout=layout) != 0:
            failed.append(day)

    print(f"\n{RULE}")
    print(f"Completed: {len(days) - len(failed)}/{len(days)} days ran successfully")
    if failed:
        print(f"  Failed: days {', '.join(map(str, failed))}")
    print(f"{RULE}\n")
    return 1 if failed else 0


def test_year(year: int, layout: Layout = repo) -> int:
    """Check the examples of every day of a year that has tests."""
    passed, failed, untested = [], [], []
    for day in layout.solved_days(year):
        code = run_day(year, day, test_only=True, layout=layout)
        if code == 0:
            passed.append(day)
        elif code == EXIT_NO_TESTS:
            untested.append(day)
        else:
            failed.append(day)

    print(RULE)
    print(f"Tests for {year}: {len(passed)} passed, {len(failed)} failed")
    if failed:
        print(f"  Failed:   days {', '.join(map(str, failed))}")
    if untested:
        print(f"  No tests: days {', '.join(map(str, untested))}")
    print(f"{RULE}\n")
    return 1 if failed else 0
