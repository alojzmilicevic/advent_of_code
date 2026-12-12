#!/usr/bin/env python3
"""
Advent of Code CLI Tool
"""

import os
import subprocess
import sys
from pathlib import Path

# Add project root to path so we can import modules
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from cli.aoc_downloader import download_input, get_session_cookie, setup_session_cookie
from cli.constants import (
    INPUT_FILENAME,
    INPUTS_DIR,
    OLD_PART1_FILENAME,
    SOLUTION_FILENAME,
)
from cli.create_next_day import create_day_folder, find_latest_year, find_next_day
from cli.create_next_day import main as create_next_day
from cli.readme_generator import main as generate_readme
from common.solution import EXIT_NO_TESTS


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


def show_help():
    """Display help information."""
    help_text = """
Advent of Code CLI Tool
=======================

Usage: aoc [OPTION] [ARGS]

Options:
  -n, --next        Create the next day's folder structure with template files
  -d, --download    Download input for a specific day (or today's day)
  -run              Run solution(s) for a specific year/day/part
  -t, --test        Check solution(s) against the example answers in `tests`
  -s, --setup       Setup your Advent of Code session cookie
  -r, --readme      Generate README files for all years based on metadata
  -h, --help        Show this help message and exit

Examples:
  aoc -n                    # Create next day (e.g., day 10)
  aoc --next                # Same as above
  aoc -d                    # Download input for today's/latest day
  aoc -d 5                  # Download input for day 5 (latest year)
  aoc -d 2024 5             # Download input for year 2024, day 5
  aoc --download 5          # Same as -d 5
  aoc -run 2025             # Run ALL days for year 2025
  aoc -run 5                # Run day 5 (latest year, both parts)
  aoc -run 5 2              # Run day 5 part2 (latest year)
  aoc -run 2024 5           # Run year 2024, day 5 (both parts)
  aoc -run 2024 5 2         # Run year 2024, day 5, part2
  aoc -t                    # Test the latest day
  aoc -t 5                  # Test day 5 (latest year)
  aoc -t 2025               # Test ALL days of 2025 that have tests
  aoc -t 2024 5             # Test year 2024, day 5
  aoc -s                    # Setup session cookie
  aoc --setup               # Same as above
  aoc -r                    # Generate all README files
  aoc -r 2025               # Generate README for year 2025 only
  aoc --readme              # Same as above
  aoc -h                    # Show this help

Description:
  -n, --next
      Automatically detects the latest year and creates the next day's folder
      with solution.py, and input.txt and test.input.txt in inputs/.

  -d, --download [year] [day]
      Download input from adventofcode.com for the specified day.
      If no arguments: downloads for the latest day in the latest year
      If one argument: downloads for that day in the latest year
      If two arguments: downloads for specified year and day
      Requires session cookie (see --setup)

  -s, --setup
      Interactive setup to save your Advent of Code session cookie.
      This is required for downloading inputs.

  -r, --readme [year]
      Generates README.md files for each year folder based on the metadata.py
      files, creating a table of problems and solutions.
      If year is provided, only generates README for that year.

  -run <year|day> [day] [part]
      Run solution(s) for a specific year/day/part.
      If one argument > 25: runs ALL days for that year (e.g., -run 2021)
      If one argument <= 25: runs that day in the latest year (e.g., -run 5)
      If two arguments (year, day): runs both parts for that year/day
      If two arguments (day, part): runs that part for latest year
      If three arguments: runs specified year, day, and part
      Part defaults to running both parts if not specified.
      Parts with `tests` are checked on their examples first, and a part
      whose example fails is not run on the real input.

  -t, --test [year|day] [day]
      Run only the examples listed in the Day class's `tests`, e.g.
          tests = {1: 42, 2: [1337, ("test.b.input.txt", 99)]}
      Exits with 1 if any example fails.
      No arguments: the latest day. One argument > 25: every day of that
      year (days without tests are skipped). Otherwise like -run.

  -h, --help
      Displays this help message with all available commands.
"""
    print(help_text)


def handle_download(args):
    """Handle the download command."""
    # Find the index of -d or --download flag and get arguments after it
    try:
        if "-d" in args:
            flag_idx = args.index("-d")
        else:
            flag_idx = args.index("--download")
        extra_args = args[flag_idx + 1 :]
    except ValueError:
        extra_args = []

    if len(extra_args) == 0:
        # No arguments: use latest year and next day
        year = find_latest_year()
        day = find_next_day(year)
        print(f"Downloading input for year {year}, day {day}...")
    elif len(extra_args) == 1:
        # One argument: day only, use latest year
        year = find_latest_year()
        try:
            day = int(extra_args[0])
        except ValueError:
            print(f"Error: Invalid day number '{extra_args[0]}'")
            sys.exit(1)
        print(f"Downloading input for year {year}, day {day}...")
    elif len(extra_args) >= 2:
        # Two arguments: year and day
        try:
            year = int(extra_args[0])
            day = int(extra_args[1])
        except ValueError:
            print("Error: Invalid year or day number")
            sys.exit(1)
        print(f"Downloading input for year {year}, day {day}...")

    # Validate day
    if not 1 <= day <= 25:
        print(f"Error: Day must be between 1 and 25, got {day}")
        sys.exit(1)

    # Check if session cookie exists
    if not get_session_cookie():
        print("\nNo session cookie found!")
        print("Run 'aoc --setup' to configure your session cookie.")
        sys.exit(1)

    # Determine output path
    project_root = Path(__file__).parent.parent
    day_path = project_root / "years" / str(year) / str(day)

    # If day folder doesn't exist, create it with all template files
    if not day_path.exists():
        print("Day folder doesn't exist, creating with templates...")
        if create_day_folder(year, day, auto_download=True):
            print(f"✓ Successfully created day {day} for year {year}")
        else:
            print("✗ Failed to create day folder")
            sys.exit(1)
    else:
        # Day exists, just download input if it doesn't exist or is empty
        input_path = day_path / INPUTS_DIR / INPUT_FILENAME
        input_path.parent.mkdir(exist_ok=True)
        if input_path.exists() and input_path.stat().st_size > 0:
            print(f"Input file already exists at {input_path}")
            print("Skipping download to avoid overwriting.")
        else:
            if download_input(year, day, input_path):
                print(f"✓ Successfully downloaded to {input_path}")
            else:
                print("✗ Failed to download input")
                sys.exit(1)


def handle_readme(args):
    """Handle the readme command."""
    try:
        if "-r" in args:
            flag_idx = args.index("-r")
        else:
            flag_idx = args.index("--readme")
        extra_args = args[flag_idx + 1 :]
    except ValueError:
        extra_args = []

    if len(extra_args) >= 1:
        try:
            year = int(extra_args[0])
            print(f"Generating README for year {year}...")
            generate_readme(year)
        except ValueError:
            print(f"Error: Invalid year '{extra_args[0]}'")
            sys.exit(1)
    else:
        generate_readme()


def run_all_days_for_year(year):
    """Run all solutions for a given year."""
    year_path = project_root / "years" / str(year)

    if not year_path.exists():
        print(f"Error: Year {year} directory not found")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print(f"Running all solutions for year {year}")
    print(f"{'=' * 60}\n")

    # Get all day directories (numeric folders)
    day_dirs = sorted(
        [d for d in year_path.iterdir() if d.is_dir() and d.name.isdigit()],
        key=lambda x: int(x.name),
    )

    if not day_dirs:
        print(f"No day directories found in year {year}")
        sys.exit(0)

    total_days = len(day_dirs)
    success_count = 0

    for day_dir in day_dirs:
        day = day_dir.name
        script_path = day_dir / SOLUTION_FILENAME

        if not script_path.exists():
            # Fallback to old structure
            script_path = day_dir / OLD_PART1_FILENAME

        if not script_path.exists():
            print(f"Day {day:>2}: SKIP ({SOLUTION_FILENAME} not found)")
            continue

        print(f"\nDay {day:>2}:")
        print("-" * 60)

        sys.stdout.flush()  # keep our output ahead of the solution's when redirected
        result = subprocess.run(
            [sys.executable, script_path.name],
            cwd=script_path.parent,
            capture_output=False,
        )

        if result.returncode == 0:
            success_count += 1
        else:
            print(f"ERROR: Day {day} failed with return code {result.returncode}")

    print(f"\n{'=' * 60}")
    print(f"Completed: {success_count}/{total_days} days ran successfully")
    print(f"{'=' * 60}\n")


def find_script(year, day):
    """The solution file for a day, or None."""
    day_path = project_root / "years" / str(year) / str(day)
    for name in (SOLUTION_FILENAME, OLD_PART1_FILENAME):
        if (day_path / name).exists():
            return day_path / name
    return None


def run_tests_for_day(script_path):
    """Run a solution with AOC_TEST_ONLY set. Returns its exit code."""
    sys.stdout.flush()  # keep our output ahead of the solution's when redirected
    env = {**os.environ, "AOC_TEST_ONLY": "1"}
    return subprocess.run(
        [sys.executable, script_path.name], cwd=script_path.parent, env=env
    ).returncode


def test_all_days_for_year(year):
    """Check the examples of every day in a year that has tests."""
    year_path = project_root / "years" / str(year)
    if not year_path.exists():
        print(f"Error: Year {year} directory not found")
        sys.exit(1)

    days = sorted(
        int(d.name) for d in year_path.iterdir() if d.is_dir() and d.name.isdigit()
    )
    passed, failed, untested = [], [], []
    for day in days:
        script_path = find_script(year, day)
        if script_path is None:
            continue
        code = run_tests_for_day(script_path)
        if code == 0:
            passed.append(day)
        elif code == EXIT_NO_TESTS:
            untested.append(day)
        else:
            failed.append(day)

    print(f"{'=' * 60}")
    print(f"Tests for {year}: {len(passed)} passed, {len(failed)} failed")
    if failed:
        print(f"  Failed:   days {', '.join(map(str, failed))}")
    if untested:
        print(f"  No tests: days {', '.join(map(str, untested))}")
    print(f"{'=' * 60}\n")
    sys.exit(1 if failed else 0)


def handle_test(args):
    """Handle the test command."""
    flag = "-t" if "-t" in args else "--test"
    extra_args = args[args.index(flag) + 1 :]

    try:
        numbers = [int(a) for a in extra_args[:2]]
    except ValueError:
        print("Error: Invalid arguments")
        print("Usage: aoc -t [year] [day]")
        sys.exit(1)

    year = find_latest_year()
    if not numbers:
        day = find_next_day(year) - 1
    elif len(numbers) == 1 and numbers[0] > 25:
        test_all_days_for_year(numbers[0])
    elif len(numbers) == 1:
        day = numbers[0]
    else:
        year, day = numbers

    script_path = find_script(year, day)
    if script_path is None:
        print(f"Error: No solution found for year {year}, day {day}")
        sys.exit(1)

    code = run_tests_for_day(script_path)
    # "No tests" is not an error when asking for a single day
    sys.exit(0 if code == EXIT_NO_TESTS else code)


def handle_run(args):
    """Handle the run command."""
    try:
        flag_idx = args.index("-run")
        extra_args = args[flag_idx + 1 :]
    except ValueError:
        extra_args = []

    if len(extra_args) == 0:
        print("Error: Please specify at least a year or day number")
        print("Usage: aoc -run <year> [day] [part]")
        sys.exit(1)

    # Parse arguments
    year = find_latest_year()
    day = None
    part = None  # None = both parts

    if len(extra_args) == 1:
        # Could be just day (-run 5) or just year (-run 2021)
        try:
            value = int(extra_args[0])
            # If value > 25, treat as year and run all days
            if value > 25:
                year = value
                # Run all days for this year
                run_all_days_for_year(year)
                sys.exit(0)
            else:
                # Just a day number
                day = value
        except ValueError:
            print(f"Error: Invalid number '{extra_args[0]}'")
            sys.exit(1)
    elif len(extra_args) == 2:
        # Could be (day, part) or (year, day)
        try:
            first = int(extra_args[0])
            second = int(extra_args[1])

            # If first arg > 25, it's probably a year
            if first > 25:
                year = first
                day = second
            else:
                day = first
                part = second
        except ValueError:
            print("Error: Invalid arguments")
            sys.exit(1)
    elif len(extra_args) >= 3:
        # year, day, part
        try:
            year = int(extra_args[0])
            day = int(extra_args[1])
            part = int(extra_args[2])
        except ValueError:
            print("Error: Invalid arguments")
            sys.exit(1)

    # Validate
    if not 1 <= day <= 25:
        print(f"Error: Day must be between 1 and 25, got {day}")
        sys.exit(1)
    if part not in (None, 1, 2):
        print(f"Error: Part must be 1 or 2, got {part}")
        sys.exit(1)

    # Find the file (look for solution.py first, fallback to part{part}.py for older structure)
    script_path = project_root / "years" / str(year) / str(day) / SOLUTION_FILENAME

    if not script_path.exists():
        # Fallback to old structure
        script_path = (
            project_root / "years" / str(year) / str(day) / f"part{part or 1}.py"
        )

    if not script_path.exists():
        print(f"Error: File not found: {script_path}")
        sys.exit(1)

    # Solution.solve() reads AOC_PART to run only that part
    env = dict(os.environ)
    env.pop("AOC_PART", None)
    if part is not None:
        env["AOC_PART"] = str(part)

    # Run the script from its directory so relative imports work
    sys.stdout.flush()  # keep our output ahead of the solution's when redirected
    result = subprocess.run(
        [sys.executable, script_path.name], cwd=script_path.parent, env=env
    )
    sys.exit(result.returncode)


def main():
    """Main entry point for the CLI."""
    use_utf8_output()

    # If no arguments provided, show help
    if len(sys.argv) == 1:
        show_help()
        sys.exit(0)

    # Check for flags
    if "-h" in sys.argv or "--help" in sys.argv:
        show_help()
    elif "-n" in sys.argv or "--next" in sys.argv:
        create_next_day()
    elif "-r" in sys.argv or "--readme" in sys.argv:
        handle_readme(sys.argv)
    elif "-s" in sys.argv or "--setup" in sys.argv:
        setup_session_cookie()
    elif "-d" in sys.argv or "--download" in sys.argv:
        handle_download(sys.argv)
    elif "-t" in sys.argv or "--test" in sys.argv:
        handle_test(sys.argv)
    elif "-run" in sys.argv:
        handle_run(sys.argv)
    else:
        print("Error: Unknown option. Use -h or --help for usage information.")
        sys.exit(1)


if __name__ == "__main__":
    main()
