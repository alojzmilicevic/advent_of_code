"""Create a day: folder, solution template, inputs and metadata."""

from __future__ import annotations

from cli import aoc_client, emoji
from common import metadata
from common.layout import (
    INPUT_FILENAME,
    INPUTS_DIR,
    SOLUTION_FILENAME,
    TEST_INPUT_FILENAME,
    Layout,
    repo,
)

SOLUTION_TEMPLATE = """# tags:
from common.solution import Solution


class Day(Solution):
    # Example answers, checked before the real input (aoc test to run only these)
    # tests = {1: None, 2: None}

    def part1(self):
        # self.data is parse_input(input), by default a list of lines
        return None

    def part2(self):
        return None


Day().solve()
"""


def create_day(
    year: int, day: int, download: bool = True, layout: Layout = repo
) -> bool:
    """Create years/<year>/<day>/ with a solution template and inputs.
    False if the day already exists."""
    year_dir = layout.year_dir(year)
    day_dir = layout.day_dir(year, day)
    if day_dir.exists():
        print(f"Day {day} of {year} already exists!")
        return False

    if not year_dir.exists():
        print(f"Created year folder {year}")
    day_dir.mkdir(parents=True)
    (year_dir / "__init__.py").touch()
    print(f"Created day folder {year}/{day}")

    layout.solution_file(year, day).write_text(
        SOLUTION_TEMPLATE, encoding="utf-8", newline="\n"
    )
    print(f"  Created {SOLUTION_FILENAME}")

    layout.inputs_dir(year, day).mkdir()
    if not (
        download
        and aoc_client.session_cookie(layout)
        and download_input(year, day, layout)
    ):
        layout.input_file(year, day).touch()
        print(f"  Created empty {INPUTS_DIR}/{INPUT_FILENAME}")
    layout.input_file(year, day, TEST_INPUT_FILENAME).touch()
    print(f"  Created {INPUTS_DIR}/{TEST_INPUT_FILENAME}")

    add_metadata(year, day, layout=layout)
    return True


def download_input(year: int, day: int, layout: Layout = repo) -> bool:
    """Download a day's input to inputs/input.txt. Prints what happened."""
    path = layout.input_file(year, day)
    try:
        content = aoc_client.fetch_input(year, day, layout)
    except aoc_client.AocError as e:
        print(f"  ✗ Could not download {INPUT_FILENAME}: {e}")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    # newline="\n" keeps LF endings (Windows would otherwise write CRLF)
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"  ✓ Downloaded {INPUTS_DIR}/{INPUT_FILENAME}")
    return True


def add_metadata(
    year: int, day: int, interactive: bool = True, layout: Layout = repo
) -> dict:
    """Make sure metadata.json has a name and emoji for the day: the title
    comes from adventofcode.com, the emoji from the title (or a prompt)."""
    existing = metadata.day_info(year, day, layout)
    if existing:
        return existing

    try:
        title = aoc_client.fetch_title(year, day, layout)
    except aoc_client.AocError as e:
        print(f"  Could not fetch the puzzle title: {e}")
        title = None
    title = title or f"Day {day}"
    print(f'  Puzzle title: "{title}"')

    chosen = emoji.suggest(title)
    if chosen:
        print(f"  Auto-selected emoji: {chosen}")
    else:
        chosen = emoji.ask(title) if interactive else emoji.DEFAULT_EMOJI

    metadata.set_day_info(year, day, title, chosen, layout)
    print(f"  ✓ Added metadata: {chosen} {title}")
    return {"name": title, "emoji": chosen}
