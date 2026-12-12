"""Generate years/<year>/README.md and the years table in the root README."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from common import metadata
from common.layout import SOLUTION_FILENAME, Layout, days_in_year, repo

YEARS_START = "<!-- years:start -->"
YEARS_END = "<!-- years:end -->"

# [ \t]* so an empty "# tags:" line doesn't run on into the next line
TAGS_RE = re.compile(r"^#[ \t]*tags:[ \t]*(.*)$", re.IGNORECASE | re.MULTILINE)


def get_tags(source: str) -> str:
    """Tags from a '# tags: bfs, dp' line, or ''."""
    match = TAGS_RE.search(source)
    if not match:
        return ""
    return ", ".join(t.strip() for t in match.group(1).split(",") if t.strip())


def is_stub(func: ast.FunctionDef) -> bool:
    """A part that only does `return None` or `pass` (docstrings/comments ignored)."""
    body = [
        s
        for s in func.body
        if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))
    ]
    if len(body) != 1:
        return False
    s = body[0]
    if isinstance(s, ast.Pass):
        return True
    return isinstance(s, ast.Return) and (
        s.value is None or (isinstance(s.value, ast.Constant) and s.value.value is None)
    )


def count_stars(source: str) -> int:
    """Parts with a real implementation: 0, 1 or 2."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return 0
    parts = {
        node.name: node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name in ("part1", "part2")
    }
    return sum(1 for f in parts.values() if not is_stub(f))


def year_readme(year: int, layout: Layout = repo) -> str | None:
    """The README of a year, or None if it has no metadata.json."""
    info = metadata.load(year, layout)
    if not info:
        return None

    rows = []
    total_stars = 0
    for day in layout.solved_days(year):
        day_info = info.get(str(day))
        if day_info is None:
            print(f"    Skipping day {day} (no metadata entry)")
            continue
        source = layout.solution_file(year, day).read_text(encoding="utf-8")
        stars = count_stars(source)
        total_stars += stars
        title = (
            f"[{day_info['name']}](https://adventofcode.com/{year}/day/{day}) "
            f"{day_info['emoji']}"
        )
        link = f"[Part 1 & 2]({day}/{SOLUTION_FILENAME})"
        rows.append((str(day), title, "⭐" * stars, link, get_tags(source)))

    total_days = days_in_year(year)
    lines = [
        f"# 🎄 🎅 Advent of code {year} 🎅 🎄",
        f"My Advent of Code (Season {year}) solutions written in Python 😀",
        "",
        f"**{len(rows)} / {total_days} days · {total_stars} / {total_days * 2} ⭐**",
        "",
        "|#|Problem ☃|Stars|Solution ❄|Tags|",
        "|---|-------------|:---:|:-------------:|---|",
        *("|" + "|".join(row) + "|" for row in rows),
    ]
    return "\n".join(lines) + "\n"


def years_table(layout: Layout = repo) -> str:
    """The table of years for the root README, newest first."""
    rows = ["| Year | Days solved | Solutions |", "|------|:-----------:|-----------|"]
    for year in reversed(layout.years()):
        solved = len(layout.solved_days(year))
        rows.append(
            f"| {year} | {solved} / {days_in_year(year)} "
            f"| [years/{year}](years/{year}/README.md) |"
        )
    return "\n".join(rows)


def update_root_readme(layout: Layout = repo):
    """Rewrite the years table in the root README, between the years markers."""
    path = layout.readme_file
    text = path.read_text(encoding="utf-8")
    if YEARS_START not in text or YEARS_END not in text:
        print(f"  Skipping README.md (no {YEARS_START} / {YEARS_END} markers)")
        return
    before, rest = text.split(YEARS_START, 1)
    _, after = rest.split(YEARS_END, 1)
    _write(path, f"{before}{YEARS_START}\n{years_table(layout)}\n{YEARS_END}{after}")
    print("  Updated README.md years table")


def generate(year: int | None = None, layout: Layout = repo):
    """Write the README of one year (or every year), then the root table."""
    years = [year] if year else layout.years()
    print(f"Generating README files for years: {years}")
    for y in years:
        text = year_readme(y, layout)
        if text is None:
            print(f"  Skipping {y} (no metadata.json)")
            continue
        _write(layout.year_readme_file(y), text)
        print(f"  Generated years/{y}/README.md")
    update_root_readme(layout)
    print("\nREADME generation complete!")


def _write(path: Path, text: str):
    path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    generate()
