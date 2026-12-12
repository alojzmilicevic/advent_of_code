"""Base solution class for Advent of Code problems."""

from __future__ import annotations

import inspect
import json
import os
import sys
import time
import traceback
from functools import cached_property
from pathlib import Path
from typing import ClassVar

INPUT = "input.txt"
TEST_INPUT = "test.input.txt"
# Input files live in this subfolder of the day (the day folder itself
# is still searched, for files not moved there)
INPUTS_DIR = "inputs"
PART_METHODS = {1: "part1", 2: "part2", "run": "run"}
# Exit codes when only running tests (aoc -t): pytest uses 5 for "no tests"
EXIT_TESTS_FAILED = 1
EXIT_NO_TESTS = 5


def get_day_metadata(year_dir: Path, day: str) -> dict | None:
    """Load metadata for a specific day from metadata.json."""
    metadata_path = year_dir / "metadata.json"
    if metadata_path.exists():
        try:
            with open(metadata_path, "r", encoding="utf-8") as f:
                metadata = json.load(f)
                return metadata.get(day)
        except (json.JSONDecodeError, KeyError):
            pass
    return None


class Solution:
    # Expected answers for the example input, checked before the real input.
    #   tests = {1: 42, 2: 1337}                          # test.input.txt
    #   tests = {2: [1337, ("test.b.input.txt", 99)]}     # several examples
    # Keys are 1, 2 (part1/part2) or "run" (for a run() solution).
    tests: ClassVar[dict] = {}

    def __init__(
        self, input_file: str | None = None, test: bool = False, is_test: bool = False
    ):
        # The day folder is where the Day class is defined (not where it is
        # created from, which may be this file when running tests)
        if type(self) is not Solution:
            caller_dir = Path(inspect.getfile(type(self))).resolve().parent
        else:
            caller_dir = Path(inspect.stack()[1].filename).resolve().parent

        self.dir = caller_dir

        # True when running on an example, e.g. to use a smaller grid size
        self.is_test = test or is_test

        if input_file is None:
            input_file = TEST_INPUT if test else INPUT
        self.input_path = self.path(input_file)

        # Extract year and day from path (years/{year}/{day}/...)
        self.day = caller_dir.name
        self.year = caller_dir.parent.name

        # Load metadata (name, emoji)
        self._metadata = get_day_metadata(caller_dir.parent, self.day)

        if self.input_path.exists():
            self.raw_input = self.input_path.read_text(encoding="utf-8").strip()
            self.data = self.parse_input(self.raw_input)
        else:
            self.raw_input = ""
            self.data = []

    def path(self, filename: str | Path) -> Path:
        """Where an input file of this day is: inputs/<filename>, or
        <filename> in the day folder. Missing files point into inputs/."""
        filename = Path(filename)
        if filename.is_absolute():
            return filename
        for folder in (self.dir / INPUTS_DIR, self.dir):
            if (folder / filename).exists():
                return folder / filename
        return self.dir / INPUTS_DIR / filename

    def read(self, filename: str) -> str:
        """Raw, stripped text of an input file of this day ("" if missing)."""
        path = self.path(filename)
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8").strip()

    def load(self, filename: str):
        """An input file of this day, parsed with parse_input.
        Example: self.load("test.input.b.txt")
        """
        return self.parse_input(self.read(filename))

    # Test input (test.input.txt), loaded the first time you use it
    @cached_property
    def test_raw_input(self) -> str:
        return self.read(TEST_INPUT)

    @cached_property
    def test_data(self):
        return self.parse_input(self.test_raw_input)

    @property
    def title(self) -> str:
        """Get the puzzle title from metadata."""
        if self._metadata:
            return self._metadata.get("name", "")
        return ""

    @property
    def emoji(self) -> str:
        """Get the puzzle emoji from metadata."""
        if self._metadata:
            return self._metadata.get("emoji", "")
        return ""

    def parse_input(self, raw: str):
        return raw.splitlines()

    def part1(self) -> int | str | None:
        return None

    def part2(self) -> int | str | None:
        return None

    def run(self) -> int | str | None:
        return None

    def _print_header(self) -> str:
        """Print the day header and return the arrow to use after it."""
        title = self.title if self.title else "Advent of Code"
        emoji = f" {self.emoji}" if self.emoji else ""

        try:
            print()
            print(f"🎄 Year {self.year} · Day {self.day}{emoji}")
            print(f"   {title}")
            print("─" * 40)
            return "→"
        except UnicodeEncodeError:
            # Fallback for Windows terminals with limited encoding
            print()
            print(f"Year {self.year} - Day {self.day}")
            print(f"   {title}")
            print("-" * 40)
            return "->"

    def _test_cases(self) -> list[tuple]:
        """self.tests as a list of (part, filename, expected)."""
        cases = []
        for part, spec in self.tests.items():
            if part not in PART_METHODS:
                raise ValueError(f"tests key must be 1, 2 or 'run', got {part!r}")
            for item in spec if isinstance(spec, list) else [spec]:
                if isinstance(item, tuple):
                    filename, expected = item
                else:
                    filename, expected = TEST_INPUT, item
                cases.append((part, filename, expected))
        return cases

    def run_tests(
        self, arrow: str = "→", verbose: bool = False, parts: tuple = (1, 2)
    ) -> set:
        """Check self.tests, print one line per example and return the
        parts that failed. verbose prints the full traceback of errors.
        Only examples for `parts` (and "run") are checked."""
        failed = set()
        for part, filename, expected in self._test_cases():
            if part != "run" and part not in parts:
                continue
            label = "run" if part == "run" else f"part {part}"
            if filename != TEST_INPUT:
                label += f" ({filename})"

            if not self.path(filename).exists():
                print(f"   ❌ Test {label} {arrow} {filename} not found")
                failed.add(part)
                continue

            try:
                example = type(self)(input_file=filename, is_test=True)
                got = getattr(example, PART_METHODS[part])()
            except Exception as e:
                print(f"   ❌ Test {label} {arrow} {type(e).__name__}: {e}")
                if verbose:
                    print(traceback.format_exc())
                failed.add(part)
                continue

            if got == expected or str(got) == str(expected):
                print(f"   ✅ Test {label} {arrow} {got}")
            else:
                print(f"   ❌ Test {label} {arrow} {got}, expected {expected}")
                failed.add(part)
        return failed

    def solve(self):
        arrow = self._print_header()

        # aoc -t: only check the examples, and tell the caller how it went
        if os.environ.get("AOC_TEST_ONLY"):
            if not self.tests:
                print("   No tests: add tests = {1: ...} to the Day class")
                print()
                sys.exit(EXIT_NO_TESTS)
            failed = self.run_tests(arrow, verbose=True)
            print()
            sys.exit(EXIT_TESTS_FAILED if failed else 0)

        # aoc -run <day> <part>: only that part (run() solutions ignore it)
        only = os.environ.get("AOC_PART")
        parts = (int(only),) if only in ("1", "2") else (1, 2)

        # A part whose example fails is not run on the real input
        failed = self.run_tests(arrow, parts=parts) if self.tests else set()

        # Check if run() was overridden
        if type(self).run is not Solution.run:
            if "run" in failed:
                print(f"   {arrow} skipped (test failed)")
            else:
                answer, took = _timed(self.run)
                print(f"   {arrow} {answer}  ({took})")
            print()
            return

        # Otherwise use part1/part2
        for part in parts:
            if part in failed:
                print(f"   Part {part} {arrow} skipped (test failed)")
                continue
            answer, took = _timed(getattr(self, PART_METHODS[part]))
            if answer is not None:
                print(f"   Part {part} {arrow} {answer}  ({took})")

        print()


def _timed(func) -> tuple:
    """Call func and return (result, how long it took as text). The first
    part also pays for reading and parsing the input."""
    start = time.perf_counter()
    result = func()
    seconds = time.perf_counter() - start
    took = f"{seconds * 1000:.0f} ms" if seconds < 1 else f"{seconds:.2f} s"
    return result, took
