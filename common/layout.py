"""Where everything lives. The one place that knows the folder layout:

    years/<year>/
      metadata.json        # name and emoji of each day
      README.md
      <day>/
        solution.py
        inputs/input.txt, inputs/test.input.txt, ...

Use the shared `repo` (this checkout), or Layout(some_root) in tests.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

SOLUTION_FILENAME = "solution.py"
INPUTS_DIR = "inputs"
INPUT_FILENAME = "input.txt"
TEST_INPUT_FILENAME = "test.input.txt"
METADATA_FILENAME = "metadata.json"
README_FILENAME = "README.md"
SESSION_FILENAME = ".aoc_session"

MAX_DAY = 25


def days_in_year(year: int) -> int:
    """Puzzles in an Advent of Code event: 25 until 2024, 12 from 2025 on."""
    return 12 if int(year) >= 2025 else 25


def _numbered_dirs(folder: Path) -> list[int]:
    """Names of the numeric subfolders of folder, sorted ([] if missing)."""
    if not folder.is_dir():
        return []
    return sorted(
        int(d.name) for d in folder.iterdir() if d.is_dir() and d.name.isdigit()
    )


class Layout:
    def __init__(self, root: Path | str):
        self.root = Path(root)
        self.years_dir = self.root / "years"
        self.session_file = self.root / SESSION_FILENAME
        self.readme_file = self.root / README_FILENAME

    # Paths
    def year_dir(self, year: int) -> Path:
        return self.years_dir / str(year)

    def day_dir(self, year: int, day: int) -> Path:
        return self.year_dir(year) / str(day)

    def solution_file(self, year: int, day: int) -> Path:
        return self.day_dir(year, day) / SOLUTION_FILENAME

    def inputs_dir(self, year: int, day: int) -> Path:
        return self.day_dir(year, day) / INPUTS_DIR

    def input_file(self, year: int, day: int, name: str = INPUT_FILENAME) -> Path:
        return self.inputs_dir(year, day) / name

    def metadata_file(self, year: int) -> Path:
        return self.year_dir(year) / METADATA_FILENAME

    def year_readme_file(self, year: int) -> Path:
        return self.year_dir(year) / README_FILENAME

    # What exists
    def years(self) -> list[int]:
        return _numbered_dirs(self.years_dir)

    def days(self, year: int) -> list[int]:
        """Day folders of a year, with or without a solution."""
        return _numbered_dirs(self.year_dir(year))

    def solved_days(self, year: int) -> list[int]:
        """Days of a year that have a solution file."""
        return [d for d in self.days(year) if self.solution_file(year, d).exists()]

    def latest_year(self) -> int:
        """The newest year folder, or this year if there are none."""
        years = self.years()
        return years[-1] if years else datetime.now().year

    def latest_day(self, year: int) -> int | None:
        days = self.days(year)
        return days[-1] if days else None

    def next_day(self, year: int) -> int:
        """The first day after the newest day folder of a year."""
        return (self.latest_day(year) or 0) + 1


repo = Layout(Path(__file__).resolve().parent.parent)
