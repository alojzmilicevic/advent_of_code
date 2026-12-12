from cli.readme_generator import (
    YEARS_END,
    YEARS_START,
    count_stars,
    get_tags,
    update_root_readme,
    year_readme,
)

BOTH_PARTS = """# tags: bfs, dp
class Day:
    def part1(self):
        return 1

    def part2(self):
        return 2
"""

ONE_PART = """# tags:
from common.solution import Solution

class Day(Solution):
    def part1(self):
        return 1

    def part2(self):
        \"\"\"Not done yet.\"\"\"
        return None
"""


def test_tags():
    assert get_tags(BOTH_PARTS) == "bfs, dp"
    # An empty tags line must not pick up the next line
    assert get_tags(ONE_PART) == ""


def test_count_stars():
    assert count_stars(BOTH_PARTS) == 2
    assert count_stars(ONE_PART) == 1
    assert count_stars("def part1(:") == 0


def test_year_readme(make_repo):
    layout = make_repo({2025: {1: BOTH_PARTS, 2: ONE_PART}}, titles={1: "Start"})
    text = year_readme(2025, layout)
    assert "**2 / 12 days · 3 / 24 ⭐**" in text
    assert (
        "|1|[Start](https://adventofcode.com/2025/day/1) ⭐|⭐⭐|"
        "[Part 1 & 2](1/solution.py)|bfs, dp|"
    ) in text


def test_year_readme_without_metadata(tmp_path):
    from common.layout import Layout

    assert year_readme(2025, Layout(tmp_path)) is None


def test_root_table(make_repo):
    layout = make_repo({2021: {1: BOTH_PARTS}, 2025: {1: BOTH_PARTS, 2: ONE_PART}})
    layout.readme_file.write_text(
        f"intro\n{YEARS_START}\nold\n{YEARS_END}\noutro\n", encoding="utf-8"
    )
    update_root_readme(layout)
    text = layout.readme_file.read_text(encoding="utf-8")
    assert text.startswith("intro\n") and text.endswith("outro\n")
    assert text.index("| 2025 | 2 / 12 |") < text.index("| 2021 | 1 / 25 |")
    assert "old" not in text
