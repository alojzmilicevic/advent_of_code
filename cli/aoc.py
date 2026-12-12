#!/usr/bin/env python3
"""The aoc command: create, download, run and test Advent of Code days."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Let `python cli/aoc.py` work without installing the package
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cli import aoc_client, browser_cookie, runner, scaffold
from cli.readme_generator import generate as generate_readme
from cli.targets import Target, TargetError, resolve
from common.layout import repo
from common.solution import EXIT_NO_TESTS

EXAMPLES = """
year/day/part: any number above 25 is a year; without one, the newest year.
  aoc new                   create the next day in the newest year (+ input)
  aoc run                   run the newest day
  aoc run 5                 run day 5 (both parts)
  aoc run 5 2               run day 5, part 2
  aoc run 2024 5 2          run 2024 day 5, part 2
  aoc run 2025              run every day of 2025
  aoc test 5                check day 5 against the answers in its `tests`
  aoc test 2025             check every day of 2025 that has tests
  aoc download 2024 5       download 2024 day 5 (creates the day if missing)
  aoc readme                regenerate all READMEs
  aoc setup                 save your adventofcode.com session cookie

The old flags still work: -n, -run, -t, -d, -r, -s.
"""

# Old flag spellings, mapped to the commands that replaced them
LEGACY_FLAGS = {
    "-n": "new",
    "--next": "new",
    "-run": "run",
    "--run": "run",
    "-t": "test",
    "--test": "test",
    "-d": "download",
    "--download": "download",
    "-r": "readme",
    "--readme": "readme",
    "-s": "setup",
    "--setup": "setup",
}


def use_utf8_output():
    """
    Print ✓, emoji etc. as UTF-8. On Windows, Python before 3.15 otherwise uses
    the legacy code page when output is piped or redirected and crashes on them.
    Solutions run as child processes inherit this through PYTHONIOENCODING.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    os.environ.setdefault("PYTHONIOENCODING", "utf-8:replace")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aoc",
        description="Advent of Code helper.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", metavar="<command>")

    commands.add_parser("new", help="create the next day in the newest year")
    for name, help_text in (
        ("run", "run a day, one part of it, or a whole year"),
        ("test", "check a day (or a year) against the answers in `tests`"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument(
            "numbers", nargs="*", type=int, metavar="year/day/part", help="see below"
        )
    download = commands.add_parser(
        "download", help="download a day's input (creates the day if missing)"
    )
    download.add_argument("numbers", nargs="*", type=int, metavar="year/day")
    readme = commands.add_parser("readme", help="regenerate the READMEs")
    readme.add_argument("year", nargs="?", type=int)
    commands.add_parser("setup", help="save your adventofcode.com session cookie")
    return parser


def normalize_argv(argv: list[str]) -> list[str]:
    """Accept the old flag spellings: `aoc -run 5` is `aoc run 5`."""
    if argv and argv[0] in LEGACY_FLAGS:
        return [LEGACY_FLAGS[argv[0]], *argv[1:]]
    return argv


def main(argv: list[str] | None = None):
    use_utf8_output()
    parser = build_parser()
    args = parser.parse_args(normalize_argv(sys.argv[1:] if argv is None else argv))
    if args.command is None:
        parser.print_help()
        sys.exit(0)
    try:
        sys.exit(COMMANDS[args.command](args))
    except TargetError as e:
        parser.error(str(e))


def cmd_new(args) -> int:
    year = repo.latest_year()
    day = repo.next_day(year)
    print(f"\nCreating day {day} for year {year}...\n{'-' * 40}")
    if not scaffold.create_day(year, day):
        return 1
    print(f"{'-' * 40}\nSuccessfully created years/{year}/{day}/")
    return 0


def _target(args, default_day: int | None, allow_part: bool = True) -> Target:
    return resolve(args.numbers, repo.latest_year(), default_day, allow_part)


def cmd_run(args) -> int:
    target = _target(args, repo.latest_day(repo.latest_year()))
    if target.day is None:
        return runner.run_year(target.year)
    return runner.run_day(target.year, target.day, target.part)


def cmd_test(args) -> int:
    target = _target(args, repo.latest_day(repo.latest_year()))
    if target.day is None:
        return runner.test_year(target.year)
    code = runner.run_day(target.year, target.day, target.part, test_only=True)
    # "No tests" is not an error when asking for a single day
    return 0 if code == EXIT_NO_TESTS else code


def cmd_download(args) -> int:
    target = _target(args, repo.next_day(repo.latest_year()), allow_part=False)
    if target.day is None:
        raise TargetError("Give a day to download, e.g. `aoc download 2024 5`")
    year, day = target.year, target.day
    print(f"Downloading input for year {year}, day {day}...")

    if not aoc_client.session_cookie():
        print("\nNo session cookie found! Run 'aoc setup' first.")
        return 1
    if not repo.day_dir(year, day).exists():
        return 0 if scaffold.create_day(year, day) else 1

    path = repo.input_file(year, day)
    if path.exists() and path.stat().st_size > 0:
        print(f"Input already exists at {path}, not overwriting it.")
        return 0
    return 0 if scaffold.download_input(year, day) else 1


def cmd_readme(args) -> int:
    generate_readme(args.year)
    return 0


def cmd_setup(args) -> int:
    print(f"Session Cookie Setup\n{'=' * 50}")
    print("\nLooking for the cookie in your browser...")
    session = browser_cookie.get_browser_cookie()
    if session:
        print("✓ Found session cookie in browser!")
    else:
        print("Could not read the cookie from a browser.\n")
        print(aoc_client.COOKIE_HELP)
        session = input("\nPaste your session cookie here: ").strip()
        if not session:
            print("Error: No session cookie provided.")
            return 1
    path = aoc_client.save_session_cookie(session)
    print(f"✓ Session cookie saved to {path} (it is in .gitignore)")
    return 0


COMMANDS = {
    "new": cmd_new,
    "run": cmd_run,
    "test": cmd_test,
    "download": cmd_download,
    "readme": cmd_readme,
    "setup": cmd_setup,
}


if __name__ == "__main__":
    main()
